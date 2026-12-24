"""Deterministic pedagogical and structural validation gates."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from my_ai_teacher.db import TutorDB

VALID_STAGES: tuple[str, ...] = (
    "unseen",
    "mapped",
    "guided",
    "transfer_1",
    "mastered",
)

VALID_EXAM_MODES: tuple[str, ...] = ("standard", "exam_enem")


class ValidationError(ValueError):
    """Raised when a pedagogical or structural invariant is violated."""


@dataclass(frozen=True)
class GateReport:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_dag(db: TutorDB, topic_slug: str) -> GateReport:
    """Validate grounded syllabus sources (>=2 distinct) and acyclic prerequisite DAG."""
    errors: list[str] = []
    warnings: list[str] = []

    facts = db.list_facts(topic_slug)
    distinct_sources = {f["source"].strip().lower() for f in facts if f["source"].strip()}
    if len(distinct_sources) < 2:
        errors.append(
            f"Curriculum grounding failed: found {len(distinct_sources)} distinct source(s), "
            "need at least 2 authoritative sources in `facts` before starting."
        )

    concepts = db.list_concepts(topic_slug)
    if not concepts:
        errors.append("No concepts registered in topic DAG.")
        return GateReport(ok=False, errors=errors, warnings=warnings)

    adj: dict[str, list[str]] = {c["slug"]: list(c["prereqs"]) for c in concepts}
    known = set(adj.keys())

    # Check orphan references
    for slug, prereqs in adj.items():
        for p in prereqs:
            if p not in known:
                errors.append(f"Concept '{slug}' depends on unknown prerequisite '{p}'.")

    # Cycle detection via 3-color DFS
    color: dict[str, int] = {slug: 0 for slug in adj}  # 0=white, 1=gray, 2=black

    def dfs(node: str, stack: list[str]) -> None:
        color[node] = 1
        for dep in adj.get(node, []):
            if dep not in color:
                continue
            if color[dep] == 1:
                cycle_path = " -> ".join(stack[stack.index(dep) :] + [dep])
                errors.append(f"Prerequisite cycle detected: {cycle_path}")
            elif color[dep] == 0:
                dfs(dep, stack + [dep])
        color[node] = 2

    for slug in sorted(adj):
        if color[slug] == 0:
            dfs(slug, [slug])

    if len(concepts) == 1:
        warnings.append("Topic has only 1 concept; verify granularity.")

    return GateReport(ok=len(errors) == 0, errors=errors, warnings=warnings)


def validate_concept_promotion(
    db: TutorDB, topic_slug: str, concept_slug: str, target_stage: str
) -> GateReport:
    """Enforce observable mastery gates before advancing a concept stage."""
    errors: list[str] = []
    warnings: list[str] = []

    if target_stage not in VALID_STAGES:
        return GateReport(
            ok=False,
            errors=[f"Invalid stage '{target_stage}'. Allowed: {', '.join(VALID_STAGES)}"],
        )

    if target_stage != "unseen":
        dag_report = validate_dag(db, topic_slug)
        if not dag_report.ok:
            errors.extend(dag_report.errors)

    concept = db.get_concept(topic_slug, concept_slug)
    attempts = db.list_attempts(topic_slug, concept_slug, limit=None)

    # Check prerequisites are mastered before promoting past 'mapped'
    if target_stage in ("transfer_1", "mastered"):
        for prereq_slug in concept["prereqs"]:
            prereq = db.get_concept(topic_slug, prereq_slug)
            if prereq["stage"] not in ("transfer_1", "mastered"):
                errors.append(
                    f"Prerequisite '{prereq_slug}' is at stage '{prereq['stage']}' "
                    "(must reach at least 'transfer_1' before advancing)."
                )

    non_guess_transfers = [
        a
        for a in attempts
        if a["track"] == "transfer"
        and bool(a["passed"])
        and a["confidence"] != "guess"
    ]

    if target_stage == "transfer_1" and len(non_guess_transfers) < 1:
        errors.append(
            "Stage 'transfer_1' requires at least 1 passed, non-guess transfer attempt."
        )

    if target_stage == "mastered":
        if len(non_guess_transfers) < 2:
            errors.append(
                f"Stage 'mastered' requires at least 2 passed, non-guess transfer attempts "
                f"(found {len(non_guess_transfers)})."
            )
        if concept["needs_review"]:
            errors.append(
                "Concept is flagged `needs_review` due to a recent failure; "
                "resolve via retest/transfer before promoting to 'mastered'."
            )
        if concept["retest_due_at"] is not None:
            errors.append(
                "Concept has an unresolved high-confidence error retest pending "
                f"(due {concept['retest_due_at']})."
            )

    return GateReport(ok=len(errors) == 0, errors=errors, warnings=warnings)


def validate_quiz_item(
    options: list[str],
    correct_index: int,
    refutations: dict[str, str],
    exam_mode: str = "standard",
) -> None:
    """Validate psychometric structure of a quiz item before saving.

    - Standard mode enforces 3 options (Rodriguez 2005: optimal psychometric efficiency
      with minimal lure contamination).
    - `exam_enem` mode allows 5 options when training specifically for ENEM-style exams.
    - Every distractor MUST have a non-empty immediate refutation (Butler & Roediger 2008).
    """
    if exam_mode not in VALID_EXAM_MODES:
        raise ValidationError(
            f"Invalid exam_mode '{exam_mode}'. Allowed: {', '.join(VALID_EXAM_MODES)}"
        )

    expected_count = 5 if exam_mode == "exam_enem" else 3
    if len(options) != expected_count:
        raise ValidationError(
            f"exam_mode='{exam_mode}' requires exactly {expected_count} options "
            f"(got {len(options)})."
        )

    if any(not str(opt).strip() for opt in options):
        raise ValidationError("All quiz options must be non-empty strings.")

    if not (0 <= correct_index < len(options)):
        raise ValidationError(
            f"correct_index={correct_index} out of range for {len(options)} options."
        )

    norm_refutations: dict[str, Any] = {str(k): v for k, v in refutations.items()}
    for idx in range(len(options)):
        if idx == correct_index:
            continue
        text = str(norm_refutations.get(str(idx), "")).strip()
        if not text:
            raise ValidationError(
                f"Missing immediate refutation for distractor index {idx} "
                "(required to prevent Negative Testing Effect / lure implantation)."
            )
