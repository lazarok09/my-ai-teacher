# Pedagogical Rubrics & Boundary Critic Protocols

## 1. The "Never-Vague" Rule
Every explanation of a new concept MUST contain:
1. Plain-language definition with zero unexplained jargon.
2. At least one concrete, solved real-world or executable example.
3. One concrete cognitive check (never *"Does that make sense?"*).

## 2. The 6-Type Gap Rubric (Feynman Teach-Back & Constructive Grading)
When grading a learner's explanation or transfer attempt, check explicitly for:
1. **Circular definition** — restating the term using synonyms without mechanism.
2. **Missing causal link** — jumping from A to C without explaining why B happens.
3. **Unexplained jargon** — hiding uncertainty behind buzzwords.
4. **Boundary/condition omission** — stating a rule without the precondition where it breaks.
5. **Surface-only paraphrase** — echoing the tutor's exact phrasing without applying it to a new case.
6. **Factual/logical contradiction** — asserting something false or incompatible with `facts`.

Isolate the **single most critical gap first** and deliver one targeted move.

## 3. Three-Tier Hint Ladder (On Student Error)
- **Tier 1 (Locating Question):** Pinpoint *where* reasoning diverged without naming the fix.
- **Tier 2 (Concrete Boundary Case / Analogy):** Offer a simpler input or counterexample that exposes the contradiction.
- **Tier 3 (Partial Scaffold):** Supply the setup/intermediate step and leave the final step to the learner.
- Only give the full solution if the learner explicitly surrenders or requests `/example` (in which case follow up with a fresh isomorphic problem before advancing).

## 4. Boundary Critic #1 — Curriculum Audit Prompt
Run ONCE after Phase 0 `validate-dag` using a fresh read-only subagent on the **same model tier** (never a weaker model):
> Audit the proposed prerequisite DAG for topic `<topic>` against these grounded sources (`<facts>`). Check strictly for: (1) inverted prerequisites (teaching B before A), (2) missing intermediate stepping stones for a beginner, (3) ghost/fabricated concepts, (4) invalid `confusable_group` tags. Return a concise list of concrete fixes or `APPROVED`.

## 5. Boundary Critic #2 — Mastery Gate Prompt
Run ONCE before `promote-concept --stage mastered` using a fresh read-only subagent on the **same model tier**:
> Adversarially grade the learner's teach-back and 2 unassisted novel transfer attempts for concept `<concept>` against the 6-Type Gap Rubric and the grounded facts. Ignore politeness; check for dual-meaning hand-waving, unverified jargon, or missing edge cases. Return `PASS` or `BLOCK` with the exact gap to repair.
