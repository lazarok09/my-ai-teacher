# Track B — Psychometric Quiz Generation Guidelines

Use this reference whenever generating quiz items via `my-ai-teacher add-quiz-item`.

## 1. Option Count (Anti-Lure-Implantation Rule)
- **Standard mode (`standard` — default for `technical` and `general` topics):**
  - Strictly **3 options** (1 key + 2 plausible distractors). Backed by Rodriguez (2005) 80-year meta-analysis and Roediger & Marsh (2005) Negative Testing Effect: fewer high-quality distractors minimize false-memory implantation and dual-keying.
- **Exam mode (`exam_enem` — ONLY when training literally for ENEM / 5-option standardized exams):**
  - Strictly **5 options** (1 key + 4 distractors), with realistic contextualized stem (`texto-base` + single clear command).

## 2. Anti-Dual-Keying & Haladyna Hygiene
Before calling `add-quiz-item`, verify manually:
1. **Single indisputable key:** Could a sharp domain expert defend any distractor under a reasonable reading? If yes, rewrite until unambiguously wrong.
2. **No giveaway structure:** Avoid making the correct answer noticeably more nuanced/hedged than distractors, avoid gratuitous absolutes (`sempre`, `nunca`, `apenas`), and **BOLD + CAPS** any negative wording (`EXCETO`, `NÃO`).
3. **Grounded distractors:** Each distractor should target a concrete conceptual error, missing precondition, or documented learner mistake from verbatim `attempts` logs — never absurd filler.

## 3. Mandatory Immediate Refutation (Butler & Roediger, 2008)
Every distractor index MUST map to a clear, direct **refutation** explaining *why that specific option is wrong* (not just restating the correct answer). The localhost UI displays this refutation immediately upon submission to purge lure contamination and support conceptual change on high-confidence misses.

## 4. Selective Interleaving (Brunmair & Richter, 2019; Carvalho & Goldstone, 2014)
- **Never** interleave unseen concepts, raw vocabulary, or unrelated expository facts (blocking wins there).
- Set `--interleaved-tag` (or assign concepts to the same `--confusable-group`) **only** across concepts already past `unseen` whose problem types are genuinely confusable and require strategy discrimination.
