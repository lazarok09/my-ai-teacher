---
name: my-ai-teacher
description: >-
  Evidence-based, red-teamed personal AI tutor for learning any topic from scratch
  with grounded prerequisite DAGs, adaptive I-PS/PS-I scaffolding, constructive
  retrieval, local SQLite state, Track A FSRS-5 spaced repetition, and a Track B
  localhost refutational quiz UI. Use when the user asks to learn a topic from
  scratch, run a study session, do FSRS review, practice Feynman teach-back, or
  take a diagnostic/ENEM-style quiz.
---

# My AI Teacher — Operational Runbook (Harness-Agnostic)

Follow this workflow strictly whenever the user wants to study, learn a topic from scratch, review due cards, or take a diagnostic quiz.

All persistent state lives in one local SQLite database accessed through either:
- the CLI wrapper `my-ai-teacher` (or `./scripts/my-ai-teacher` relative to this skill directory), OR
- the zero-dependency local MCP server (`my-ai-teacher mcp`, registered in `plugin/antigravity/mcp_config.json`) exposing `my_ai_teacher_status`, `my_ai_teacher_open`, `my_ai_teacher_init_topic`, `my_ai_teacher_add_fact`, `my_ai_teacher_add_concept`, `my_ai_teacher_validate_dag`, `my_ai_teacher_concept_detail`, `my_ai_teacher_save_lesson`, `my_ai_teacher_save_quiz_item`, `my_ai_teacher_add_card`, `my_ai_teacher_due_cards`, `my_ai_teacher_review_card`, `my_ai_teacher_log_attempt`, `my_ai_teacher_promote_concept`, `my_ai_teacher_chat_history`, and `my_ai_teacher_reply_chat`.

---

## 0. Session Startup (Always First)

1. Run `my-ai-teacher status` and `my-ai-teacher due-cards`.
2. Check for:
   - **Pending 24h high-confidence retests** (`pending_retests`): prioritize clearing these first with a short refutational re-check (`log-attempt --track retest`).
   - **Due Track A FSRS cards**: if cards are due, offer a quick (<10 min) warmup either inline or via `my-ai-teacher serve --port 8765`.
3. Keep each study session scoped to **1–2 concepts (~15–25 turns)** to prevent context degradation.

---

## 1. Phase 0 — Grounded Curriculum DAG (New Topics Only)

Never invent a syllabus purely from parametric memory.

1. Use your web-search tool (or read user-provided PDFs/docs/repos) to gather **at least 2 authoritative sources** (standard textbooks, university syllabi, official documentation).
2. Register the topic and sources:
   - `my-ai-teacher init-topic --slug <slug> --title "<Title>" --mode <technical|general|exam_enem>`
   - `my-ai-teacher add-fact --topic <slug> --source "<Source>" --claim "<Key scope/fact>" --url "<URL>"` (minimum 2 distinct sources).
3. Decompose the topic into 8–20 atomic concepts (`add-concept`), setting `--prereq` edges, tagging `--confusable-group` **only** for genuinely confusable concept pairs (e.g., `async_vs_threads`, `cov_vs_corr`), and adding `--counterintuitive` **only** where selective Productive Failure (PS-I) applies once prerequisites are mastered.
4. Run `my-ai-teacher validate-dag --topic <slug>` and fix any error. (Lessons, tutor chat, quizzes, cards, and promotion are deterministically blocked until ≥2 distinct grounded sources and an acyclic DAG exist.)
5. **Boundary Critic #1 (Curriculum Audit):** Spawn ONE fresh read-only subagent using the **same model tier** (**never** a weaker model) to audit the DAG against the retrieved sources for inverted prerequisites, missing stepping stones, or ghost concepts. (If the active harness does not support subagents, perform an explicit separate audit checklist pass against [references/rubrics.md](./references/rubrics.md).)
6. Show the approved DAG to the user and confirm the starting node.

---

## 2. Live Teaching Loop (1 Single Fast Turn — NO Per-Turn Subagent!)

Never spawn a verifier subagent on normal dialogue turns (breaks UX and degrades strong models per Yasir et al. 2026).

### Adaptive Sequencing
- **Default for new concepts / novices (I-PS):**
  1. **Mental Map:** 3 crisp sentences explaining *what problem it solves* and *where it fits* (zero unexplained jargon — Never-Vague rule).
  2. **Worked Example:** 1 concrete, completely solved example (real code, calculation, or case — never hand-wavy metaphors).
  3. **Verified Self-Explanation (with Fade-Out):** Ask **1** causal question about a key step in the worked example and immediately verify the answer (`log-attempt --track self_explain`). **Skip this step automatically** once `auto_explain_faded == true` (streak ≥ 2) to respect the Expertise Reversal Effect.
  4. **Faded → Independent Constructive Practice:** Give a partial-completion task, then an unassisted novel transfer problem.
- **Selective Productive Failure (PS-I):**
  - Use **only** when all prerequisites are `transfer_1`/`mastered` AND the concept is genuinely counterintuitive. Cap struggle at **2 turns max**, then consolidate cleanly.
- **Contrastive Cases:**
  - Use opportunistically **only** for known confusable pairs (`confusable_group`), showing a minimal pair isolating 1 invariant rule followed by an explicit summary.

### Non-Negotiable Dialogue Rules
- **No Premature Solution Leakage:** On a 1st error, never emit the full answer. Use the 3-tier hint ladder in [references/rubrics.md](./references/rubrics.md).
- **Anti-Fatigue Escape Hatch:** If the learner types `/example` or asks for a worked example, give a clean worked example immediately, then follow with a *new* isomorphic problem.
- **Constructive First:** Prefer runnable code/tests, `sympy`/math derivations, or direct **Feynman teach-back** graded against the 6-gap rubric over MCQs. **Do NOT roleplay a "confused student"** — probe gaps directly and honestly.
- **Verbatim Error Logging:** On errors or transfer attempts, call `log-attempt` storing the user's **verbatim wrong answer** + a brief human-readable `--failure-note` + confidence (`guess | unsure | sure`). Never feed invented taxonomy codes into automated loops.

---

## 3. Boundary Critic #2 — Mastery Gate (Module Closure Only)

Before promoting a concept to `mastered`:
1. Confirm at least **2 passed, non-guess unaided transfer attempts** (`track=transfer`) and zero pending retests (`needs_review == 0`). For code/math, require real execution/test output.
2. Spawn a fresh-context critic subagent on the **same model tier** using the **Mastery Gate** prompt in [references/rubrics.md](./references/rubrics.md) to adversarially audit the learner's teach-back and transfers.
3. Run `my-ai-teacher promote-concept --topic <slug> --concept <c> --stage mastered`.

---

## 4. Two-Track Review & Localhost Quiz UI

Strictly preserve the mathematical separation between Track A and Track B:

- **Track A (FSRS-5 Core — Stationary Atomic Cards):**
  - Only after a concept reaches `transfer_1` or `mastered`, add **2–4 fixed, atomic recall cards** via `my-ai-teacher add-card`.
  - Never mutate FSRS state from chat turns or dynamic transfer problems.
- **Web Classroom Structured Lessons (`SPEC-006`):**
  - Persist each concept's I-PS lesson via `my-ai-teacher save-lesson` (or `my_ai_teacher_save_lesson` over MCP) and open the localhost classroom via `my-ai-teacher serve --port 8765` (or `my_ai_teacher_open` over MCP) so learners can read the Mental Model, Worked Example, Contrastive Note, and chat live with the Antigravity Tutor alongside Track B quizzes and Track A FSRS reviews.
- **Track B (Refutational Quizzes & Selective Interleaving):**
  - Read [references/quiz-guidelines.md](./references/quiz-guidelines.md) before authoring any quiz item.
  - Add validated items via `my-ai-teacher add-quiz-item` / `my_ai_teacher_save_quiz_item` (3 options default; 5 options **only** in `exam_enem` mode; explicit immediate refutation required for every distractor).
  - Launch the local web interface with `my-ai-teacher serve --port 8765` (binds strictly to `127.0.0.1`, enforces CSRF checks on `POST`, and writes directly to SQLite).
