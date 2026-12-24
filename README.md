<div align="center">

# my-ai-teacher

**Local-first, evidence-based AI learning engine — combining a localhost Web Classroom, a native Antigravity MCP tutor bridge, refutational diagnostics, and decoupled FSRS-5 spaced repetition.**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B%20stdlib--only-3776AB?logo=python&logoColor=white)](#quickstart)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0-10B981)](#architecture)
[![SQLite WAL](https://img.shields.io/badge/Storage-SQLite%20WAL-003B57?logo=sqlite&logoColor=white)](#architecture)
[![FSRS-5](https://img.shields.io/badge/Spaced%20Repetition-FSRS--5%20DSR-7C96FF)](#3-track-a-isolated-fsrs-5-spaced-repetition)
[![Local MCP](https://img.shields.io/badge/Bridge-Antigravity%20MCP-F59E0B)](#1-local-antigravity-tutor-via-mcp)

[Visual Tour](#visual-tour) ·
[Local MCP Tutor](#1-local-antigravity-tutor-via-mcp) ·
[Refutational Quiz](#2-track-b-refutational-quizzes-calibration-and-hypercorrection) ·
[FSRS-5](#3-track-a-isolated-fsrs-5-spaced-repetition) ·
[Methodology](#methodology-at-a-glance) ·
[Quickstart](#quickstart) ·
[Research Basis](#why-this-project-exists)

<br />

<img src="docs/assets/classroom-dark.png" alt="My AI Teacher — Localhost Web Classroom in Obsidian Studio dark theme showing the Prerequisite Concept Map, I-PS Lesson pane, and Antigravity MCP Tutor" width="100%" />

<sub><em>Local Web Classroom (<code>127.0.0.1</code>): prerequisite Concept Map on the left, structured I-PS lesson with syntax-highlighted code in the center, and an MCP-backed Antigravity Tutor on the right.</em></sub>

</div>

---

## In 10 Seconds: Standard LLM Chat vs. `my-ai-teacher`

| Standard LLM Chat | `my-ai-teacher` |
| --- | --- |
| Hands out turnkey answers, breeding an **illusion of competence** (-17% on unassisted exams) | **Graduated hint ladder + verified self-explanation** before unlocking full solutions |
| Hallucinates ad-hoc syllabi and loses the thread across sprawling chats | **Source-grounded prerequisite DAG** (`>= 2` authoritative sources) + **concept-scoped tutoring sessions** |
| Zero retention scheduling and blind to high-confidence misconceptions | **Decoupled two-track SQLite memory:** atomic FSRS-5 recall (Track A) + refutational quizzes with 24h hypercorrection retests (Track B) |
| Locked behind cloud SaaS platforms or extra API keys | **100% local-first (`127.0.0.1`)**, zero Python dependencies, wired straight into your coding harness (**Antigravity**, Claude Code, Cursor, Codex) |

---

## Visual Tour

- **Engineered for zero-fatigue deep study:** *Alabaster Studio* (light) and *Obsidian Studio* (dark) themes with automatic OS `prefers-color-scheme` detection, resizable split panes, **Focus Mode (`Alt+F`)**, and instant **EN / PT-BR** UI toggle.
- **Built-in syntax highlighting:** zero-dependency code blocks across lessons and tutor replies with **Dracula / Alabaster Light / Monochrome** palettes, language switcher, and one-click **Copy**.

### 1. Local Antigravity Tutor via MCP

<img src="docs/assets/tutor-chat-markdown.png" alt="My AI Teacher — Local Antigravity Tutor chat over MCP rendering rich Markdown, comparison tables, blockquotes, and syntax-highlighted code blocks" width="100%" />

- **Zero-key local harness bridge:** the tutor pane drives your local **Antigravity CLI (`agy`)** backed by the zero-dependency **`my-ai-teacher` MCP server** (`stdio`)—reusing your existing harness authentication with no extra API keys or cloud middleware.
- **Rich XSS-safe Markdown + code blocks:** renders headings, comparison tables, blockquotes, nested lists, inline code, and syntax-highlighted code fences (**Dracula / Alabaster Light / Monochrome** palettes, language switcher, and one-click **Copy**).
- **Pedagogical guardrails built into the loop:** persistent per-concept thread (`tutor_conversation_id`), pre-answer confidence calibration (`Guess / Unsure / Certain`), `/example` slash command to request fresh worked examples, and Track B attempt logging over MCP without touching FSRS state.

---

### 2. Track B: Refutational Quizzes, Calibration, and Hypercorrection

<img src="docs/assets/quiz-refutational.png" alt="My AI Teacher — Track B Refutational Quiz displaying immediate distractor refutation and automatic 24h hypercorrection retest scheduling after a high-confidence miss" width="100%" />

- **3-option psychometrics by default** (80-year meta-analysis — *Rodriguez, 2005*; 5-option mode reserved strictly for 5-choice exam prep such as `exam_enem`).
- **Pre-answer confidence calibration:** learners commit to `Guess`, `Unsure`, or `Certain` before revealing the key—surfacing lucky guesses before they masquerade as mastery.
- **Immediate distractor refutation:** instead of a bare *"Incorrect"*, every wrong choice explains **exactly why that misconception breaks down**, neutralizing the *Negative Testing Effect* (*Roediger & Marsh, 2005*).
- **Automated hypercorrection loop:** miss an item with **Certain** confidence? A **24-hour retest alert** automatically queues in the sidebar and holds the Mastery Gate until the misconception is cleared (*Butler, Fazio, & Marsh, 2011*).
- **Selective interleaving:** mixes only previously studied concepts that belong to confusable discrimination clusters.

---

### 3. Track A: Isolated FSRS-5 Spaced Repetition

<img src="docs/assets/fsrs-review.png" alt="My AI Teacher — Isolated FSRS-5 Spaced Repetition review screen displaying Stability, Difficulty, and 1–4 recall rating controls" width="100%" />

- **FSRS-5 (DSR) scheduling engine:** schedules bite-sized daily reviews (≤ 10 min/day) using deterministic **Stability (`S`)**, **Difficulty (`D`)**, and **Retrievability (`R`)** dynamics.
- **Strict mathematical isolation:** FSRS-5 runs **exclusively** on stationary, atomic recall cards. Struggling in open-ended tutor chat or novel transfer quizzes flags the concept on Track B **without contaminating** Track A memory curves.

---

## Methodology at a Glance

```mermaid
flowchart LR
    P0["Phase 0: Grounded Curriculum<br/>≥ 2 sources + Acyclic DAG"] --> IPS["I-PS Lesson<br/>Mental Model + Worked Example + Self-Explanation"]
    IPS --> TUTOR["Local Tutor (Antigravity MCP)<br/>Hint Ladder + /example"]
    TUTOR --> TB["Track B: Transfer & Diagnostics<br/>3 options + Confidence + Refutation"]
    TUTOR --> TA["Track A: FSRS-5<br/>Stationary Atomic Cards"]
    TB -->|"High-confidence miss"| RT["24h Retest<br/>(Hypercorrection)"]
    RT --> TB
    TB -->|"2 unassisted transfers (no guesses)"| GATE["Mastery Gate<br/>Concept Mastered ✓"]
```

| Pillar | What `my-ai-teacher` Enforces | Primary Evidence |
| --- | --- | --- |
| **Source-grounded curriculum (Phase 0)** | Deterministic gate blocks topics with `< 2` authoritative sources or cyclic prerequisite DAGs | Kestin et al., *Sci. Reports* 2025 |
| **Worked-example scaffolding (I-PS)** | New concepts open with a worked example + verified self-explanation that fades out after 2 consecutive passes | Ashman, Kalyuga, & Sweller, 2020; Kalyuga, 2007 |
| **Refutational retrieval & calibration** | 3 options + pre-answer confidence + immediate distractor refutation + 24h hypercorrection retest | Yang et al., 2021; Rodriguez, 2005; Butler et al., 2011 |
| **Decoupled two-track memory** | FSRS-5 on stationary cards only (Track A); code, open dialogue, and transfer quizzes on Track B | Ye, Su, & Cao, 2022 (*KDD*) |

---

## Quickstart

### 1. One-Command Multi-Harness Install (Self-Contained)

This repository is **100% self-contained** (Python 3.12 stdlib-only, zero external runtime dependencies). Replicate it on any machine or AI coding harness (Linux, WSL, or macOS):

```bash
git clone <repo-url> ~/github/my-ai-teacher
cd ~/github/my-ai-teacher

# Pick your harness (or `all` to wire every supported harness at once):
./install.sh --target antigravity   # ~/.gemini/config/plugins/my-ai-teacher + MCP + CLI + SQLite
./install.sh --target claude        # ~/.claude/skills/my-ai-teacher + CLI + SQLite
./install.sh --target cursor        # ~/.cursor/skills/my-ai-teacher + CLI + SQLite
./install.sh --target agents        # ~/.agents/skills/my-ai-teacher (Codex / OpenCode / Gemini CLI)
./install.sh --target all           # All harnesses above + CLI + SQLite

# Remove symlinks (preserves your SQLite database at ~/.local/share/my-ai-teacher/tutor.db):
./install.sh --uninstall
```

The `my-ai-teacher` skill uses **progressive disclosure**—it stays completely silent during normal engineering conversations and activates only when you ask to learn a topic, run spaced-repetition reviews, or take diagnostic quizzes.

### 2. Run the CLI & Launch the Local Web Classroom

```bash
# Create a source-grounded topic
my-ai-teacher init-topic --slug distributed-systems --title "Distributed Systems" --mode technical

# Register >= 2 authoritative sources (enforced by the Phase 0 curriculum gate)
my-ai-teacher add-fact --topic distributed-systems --source "DDIA (Kleppmann) Ch. 5-9" --claim "Replication and consensus fundamentals"
my-ai-teacher add-fact --topic distributed-systems --source "MIT 6.5840 Syllabus" --claim "Raft, Raft persistence, linearizability"

# Add concepts with prerequisite edges and validate the DAG
my-ai-teacher add-concept --topic distributed-systems --slug clocks --title "Logical Clocks (Lamport)"
my-ai-teacher add-concept --topic distributed-systems --slug raft --title "Raft Consensus" --prereq clocks
my-ai-teacher validate-dag --topic distributed-systems

# Launch the local Web Classroom (127.0.0.1 — Lessons + MCP Tutor + Quiz + FSRS backed directly by SQLite)
my-ai-teacher serve --port 8765
```

### 3. Run the Test Suite

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Why This Project Exists

**My AI Teacher** (*My AI Teacherble-Difficulty-Aligned AI Tutoring*) is a **local-first, empirically grounded, and twice red-teamed personal learning engine** designed to plug straight into AI harnesses such as **Antigravity CLI**, Claude Code, Cursor, or Codex—with zero Python dependencies, zero overengineering, and zero LLM "crutch effect."

Randomized controlled trials (RCTs) expose a sharp divide:
- **Unguarded LLM chat erodes durable learning:** in a field RCT with ~1,000 students (Bastani et al., *PNAS*, 2025), unguarded GPT-4 boosted assisted practice scores (+48%), yet caused learners to score **17% worse** on unassisted exams (**the Crutch Effect**).
- **Pedagogically structured AI tutoring multiplies gains:** Harvard's custom physics tutor (*PS2 Pal*, Kestin et al., *Scientific Reports*, 2025) more than **doubled median learning gains** in less time—*specifically* because its curriculum was expert-grounded, full solutions were gated behind step-by-step scaffolding, and understanding was actively verified.

This repository distills what **survived** both a **2001–2026 cognitive-science literature synthesis** and **two adversarial red-team audits** ([docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) and [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md)).

## Why "My AI Teacher"? What Survived Bjork & Bjork Through 2026

The name honors ***My AI Teacherble Difficulties*** (Robert & Elizabeth Bjork), without blindly adopting the 1990s formulation wholesale. By 2026, replication studies drew a clean line between robust effects and overextended claims—and `my-ai-teacher` implements **only what held up**:

- **What held up strongly:**
  - **Retrieval practice (*Testing Effect*):** a classroom meta-analysis spanning 222 studies and **48,478 students** confirmed **$g = 0.499$** (Yang et al., 2021).
  - **Pretesting (*Prequestion Effect*):** a recent meta-analysis ($k = 97$) confirmed **$g = 0.54$** on pretested targets—but a near-null effect (**$g = 0.04$**, $k = 91$) on *non*-pretested material (St. Hilaire, Chan, & Ahn, 2024): it works as a surgical attentional spotlight, not a diffuse comprehension boost.
  - **Spacing and *Learning vs. Performance*:** Soderstrom & Bjork (2015) and Bjork, Dunlosky, & Kornell (2013) directly explain why effortless fluency in an LLM chat manufactures the illusion of competence documented in Bastani et al. (2025).
- **What broke or narrowed by 2026 (pruned or strictly bounded in `my-ai-teacher`):**
  - **"Harder = better" / perceptual disfluency (e.g., *Sans Forgetica*):** failed independent replications (Taylor et al., 2020)—extraneous friction hurts; only generative, semantic effort strengthens memory.
  - **Cognitive Load Theory boundary (Sweller):** for novices lacking prior schemas on high element-interactivity material, "my-ai-teacherble" difficulties collapse into cognitive overload (Ashman, Kalyuga, & Sweller, 2020). Consequently, `my-ai-teacher` defaults to **I-PS** (worked example + fading self-explanation) on new concepts rather than blind trial-and-error.
  - **Blanket interleaving:** shrank to $g = 0.42$ overall and **reversed to negative for vocabulary ($g = -0.39$)** (Brunmair & Richter, 2019)—restricted in `my-ai-teacher` to already-acquired, confusable concept pairs.
  - ***New Theory of Disuse* (1992) as a formal math engine:** valuable as a conceptual lens (*Storage* vs. *Retrieval Strength*), but criticized for remaining verbal and effectively unfalsifiable on monotonic non-decaying storage. For actual scheduling math, `my-ai-teacher` uses **FSRS-5 (DSR)** (Ye, Su, & Cao, 2022).

## Architecture

`my-ai-teacher` is composed of four tightly decoupled layers:

1. **Source-Grounded Curriculum (Phase 0):** before teaching any topic from scratch, the tutor builds a prerequisite Directed Acyclic Graph (DAG) backed by at least two authoritative sources logged in the `facts` table. A deterministic validator blocks cycles and orphan prerequisites before Lesson 1 can start.
2. **CLI Tutor & Antigravity MCP Bridge with Adaptive Scaffolding:**
   - New concepts default to **I-PS**: a concise three-sentence mental model, a concrete worked example, and a brief, immediately verified self-explanation prompt. After two consecutive passes, the self-explanation prompt fades out automatically to prevent cognitive drag as competence grows (*Expertise Reversal*).
   - **Productive Failure** (attempting a problem before explicit instruction) is gated strictly to counterintuitive concepts whose prerequisites are already mastered, and hard-capped at two turns.
   - **Contrasting cases** surface on demand only for known confusable pairs.
   - Adversarial subagent review always runs on a **same-tier model** (never a weaker model) and fires strictly at two boundaries: Phase 0 curriculum audit and end-of-module mastery synthesis.
3. **Local SQLite (WAL) Store with Decoupled Two-Track Memory:**
   - **Track A (`cards` + FSRS-5):** stores stationary, atomic recall cards for focused ≤ 10 min/day review loops. Keeping prompts fixed preserves the statistical assumptions behind FSRS-5 Difficulty ($D$), Stability ($S$), and Retrievability ($R$).
   - **Track B (`attempts` + `quiz_items`):** captures constructive transfer work (code, open explanations, novel problems) and selective interleaving across already-seen confusable clusters. Misses here flag concepts for remediation without corrupting Track A FSRS curves.
4. **Localhost Web Interface (`127.0.0.1`):**
   - Served by a zero-dependency Python stdlib HTTP server reading and writing SQLite directly (eliminating brittle `file://` JSON shuttling).
   - Unifies the structured Web Classroom, live Antigravity Tutor chat (local MCP + XSS-safe Markdown & syntax-highlighted code), FSRS review queue (Track A), and diagnostic quizzes (Track B). Quizzes enforce 3 options by default (Rodriguez, 2005) and 5 options strictly for exam-prep modes (`exam_enem`), capture pre-answer confidence (`Guess`, `Unsure`, `Certain`), deliver immediate distractor refutation to neutralize the *Negative Testing Effect* (Roediger & Marsh, 2005), and schedule automatic 24h hypercorrection retests on high-confidence errors (Butler, Fazio, & Marsh, 2011).

## Documentation & Spec-Driven Development

- [specs/README.md](specs/README.md) — **Spec-Driven** index and full traceability matrix (`Paper → Spec → Code → Test`):
  - [SPEC-001](specs/SPEC-001-grounded-curriculum-dag.md) — Grounded Curriculum DAG & Phase 0 Audit
  - [SPEC-002](specs/SPEC-002-adaptive-scaffolding-loop.md) — Adaptive I-PS/PS-I Scaffolding & Boundary Critics
  - [SPEC-003](specs/SPEC-003-decoupled-two-track-memory.md) — Decoupled Two-Track Memory (FSRS-5 vs. Constructive Transfer)
  - [SPEC-004](specs/SPEC-004-refutational-assessment-ui.md) — Localhost Refutational Assessment & Selective Interleaving UI
  - [SPEC-005](specs/SPEC-005-multi-harness-portability.md) — Self-Sufficient Packaging & Multi-Harness Replication
  - [SPEC-006](specs/SPEC-006-web-classroom-and-mcp-bridge.md) — Localhost Web Classroom, Structured Lessons & Antigravity MCP Bridge
- [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) — Design system (*Obsidian Studio* / *Alabaster Studio*), semantic theme tokens, and syntax-highlighting palettes.
- [docs/REFERENCES.md](docs/REFERENCES.md) — Complete verified reference index (DOI / arXiv / GitHub) across all cited papers (Bjork & Bjork, Harvard, Wharton, DeepMind, Stanford, psychometrics) and audited open-source codebases.
- [docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) — Deep literature synthesis covering RCTs, meta-analytic effect sizes, and psychometrics *(PT-BR)*.
- [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md) — Complete log of both adversarial red-team audits (rejected anti-patterns, empirical rationale, and preserved boundary conditions).
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — SQLite schema, FSRS-5 equations, CLI/HTTP contracts, and harness plugin integration.

## References (APA 7th Edition)

<details>
<summary><strong>View all 45 empirical references grounding this project</strong></summary>

<br />

All empirical studies informing `my-ai-teacher`—both foundational evidence and boundary-condition/counter-evidence driving the red-team decisions in [docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) and [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md):

- Alfieri, L., Nokes-Malach, T. J., & Schunn, C. D. (2013). Learning through case comparisons: A meta-analytic review. *Educational Psychologist*, *48*(2), 87–113. https://doi.org/10.1080/00461520.2013.775712

- Ashman, G., Kalyuga, S., & Sweller, J. (2020). Problem-solving or explicit instruction: Which should go first when element interactivity is high? *Educational Psychology Review*, *32*(1), 229–247. https://doi.org/10.1007/s10648-019-09500-5

- Balepur, N., Ravichander, A., & Rudinger, R. (2024). Artifacts or abduction: How do LLMs answer multiple-choice questions without the question? In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)* (Vol. 1). Association for Computational Linguistics. https://doi.org/10.18653/v1/2024.acl-long.555

- Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., & Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *Proceedings of the National Academy of Sciences (PNAS)*, *122*(26). https://doi.org/10.1073/pnas.2422633122

- Bisra, K., Liu, Q., Nesbit, J. C., Salimi, F., & Winne, P. H. (2018). Inducing self-explanation: A meta-analysis. *Educational Psychology Review*, *30*(3), 703–725. https://doi.org/10.1007/s10648-018-9434-x

- Bjork, E. L., & Bjork, R. A. (2011). Making things hard on yourself, but in a good way: Creating my-ai-teacherble difficulties to enhance learning. In M. A. Gernsbacher, R. W. Pew, L. M. Hough, & J. R. Pomerantz (Eds.), *Psychology and the real world: Essays illustrating fundamental contributions to society* (pp. 56–64). Worth Publishers.

- Bjork, R. A., & Bjork, E. L. (1992). A new theory of disuse and an old theory of stimulus fluctuation. In A. F. Healy, S. M. Kosslyn, & R. M. Shiffrin (Eds.), *From learning processes to cognitive processes: Essays in honor of William K. Estes* (Vol. 2, pp. 35–67). Lawrence Erlbaum Associates.

- Bjork, R. A., Dunlosky, J., & Kornell, N. (2013). Self-regulated learning: Beliefs, techniques, and illusions. *Annual Review of Psychology*, *64*, 417–444. https://doi.org/10.1146/annurev-psych-113011-143823

- Brunmair, M., & Richter, T. (2019). Similarity matters: A meta-analysis of interleaved learning and its moderators. *Psychological Bulletin*, *145*(11), 1029–1052. https://doi.org/10.1037/bul0000209

- Butler, A. C., Fazio, L. K., & Marsh, E. J. (2011). The hypercorrection effect persists over a week, but high-confidence errors return. *Psychonomic Bulletin & Review*, *18*(6), 1238–1244. https://doi.org/10.3758/s13423-011-0173-y

- Butler, A. C., & Roediger, H. L. (2008). Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing. *Memory & Cognition*, *36*(3), 604–616. https://doi.org/10.3758/MC.36.3.604

- Butterfield, B., & Metcalfe, J. (2001). Errors committed with high confidence are hypercorrected. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, *27*(6), 1491–1494. https://doi.org/10.1037/0278-7393.27.6.1491

- Butterfield, B., & Metcalfe, J. (2006). The correction of errors committed with high confidence. *Metacognition and Learning*, *1*(1), 69–84. https://doi.org/10.1007/s11409-006-6894-z

- Caleon, I. S., & Subramaniam, R. (2010). Development and application of a three-tier diagnostic test to assess secondary students' understanding of waves. *International Journal of Science Education*, *32*(7), 939–961. https://doi.org/10.1080/09500690902890130

- Carvalho, P. F., & Goldstone, R. L. (2014). Putting category learning in order: Category structure and temporal arrangement affect the benefit of interleaved over blocked study. *Memory & Cognition*, *42*(3), 481–495. https://doi.org/10.3758/s13421-013-0371-0

- Chi, M. T. H., Bassok, M., Lewis, M. W., Reimann, P., & Glaser, R. (1989). Self-explanations: How students study and use examples in learning to solve problems. *Cognitive Science*, *13*(2), 145–182. https://doi.org/10.1016/0364-0213(89)90002-5

- Chi, M. T. H., & Wylie, R. (2014). The ICAP framework: Linking cognitive engagement to active learning outcomes. *Educational Psychologist*, *49*(4), 219–243. https://doi.org/10.1080/00461520.2014.965823

- Donoghue, G. M., & Hattie, J. A. C. (2021). A meta-analysis of ten learning techniques. *Frontiers in Education*, *6*, Article 581216. https://doi.org/10.3389/feduc.2021.581216

- Dunlosky, J., Rawson, K. A., Marsh, E. J., Nathan, M. J., & Willingham, D. T. (2013). Improving students' learning with effective learning techniques: Promising directions from cognitive and educational psychology. *Psychological Science in the Public Interest*, *14*(1), 4–58. https://doi.org/10.1177/1529100612453266

- Fernandez, N., Scarlatos, A., Feng, W., Woodhead, S., & Lan, A. (2024). DiVERT: Distractor generation with variational errors represented as text for math multiple-choice questions. In *Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing (EMNLP 2024)* (pp. 9063–9081). Association for Computational Linguistics. https://doi.org/10.18653/v1/2024.emnlp-main.512

- Kalyuga, S. (2007). Expertise reversal effect and its implications for learner-tailored instruction. *Educational Psychology Review*, *19*, 509–539. https://doi.org/10.1007/s10648-007-9054-3

- Kestin, G., Miller, K., Klales, A., Milbourne, T., & Ponti, G. (2025). AI tutoring outperforms in-class active learning: An RCT introducing a novel research-based design in an authentic educational setting. *Scientific Reports*, *15*, Article 17458. https://doi.org/10.1038/s41598-025-97652-6

- Kirschner, P. A., Sweller, J., & Clark, R. E. (2006). Why minimal guidance during instruction does not work: An analysis of the failure of constructivist, discovery, problem-based, experiential, and inquiry-based teaching. *Educational Psychologist*, *41*(2), 75–86. https://doi.org/10.1207/s15326985ep4102_1

- Kornell, N., Hays, M. J., & Bjork, R. A. (2009). Unsuccessful retrieval attempts enhance subsequent learning. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, *35*(4), 989–998. https://doi.org/10.1037/a0015729

- LearnLM Team (Google). (2024). LearnLM: Improving Gemini for learning. *arXiv*. https://arxiv.org/abs/2412.16429

- LearnLM Team (Google). (2024). Towards responsible development of generative AI for education: An evaluation-driven approach. *arXiv*. https://arxiv.org/abs/2407.12687

- Liu, R., Zenke, C., Liu, C., Holmes, A., Thornton, P., & Malan, D. J. (2024). Teaching CS50 with AI: Leveraging generative artificial intelligence in computer science education. In *Proceedings of the 55th ACM Technical Symposium on Computer Science Education (SIGCSE 2024)*. ACM. https://doi.org/10.1145/3626252.3630938

- Macina, J., Daheim, N., Hakimi, I., Kapur, M., Gurevych, I., & Sachan, M. (2025). MathTutorBench: A benchmark for measuring open-ended pedagogical capabilities of LLM tutors. In *Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing (EMNLP 2025)*. Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.emnlp-main.11

- Maurya, K. K., Srivatsa, K. V. A., Petukhova, K., & Kochmar, E. (2025). Unifying AI tutor evaluation: An evaluation taxonomy for pedagogical ability assessment of LLM-powered AI tutors. In *Proceedings of the 2025 Annual Conference of the Nations of the Americas Chapter of the Association for Computational Linguistics (NAACL 2025)*. Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.naacl-long.57

- Parikh, N., et al. (2025). LookAlike: Consistent distractor generation in math MCQs. *arXiv*. https://arxiv.org/abs/2505.01903

- Rodriguez, M. C. (2005). Three options are optimal for multiple-choice items: A meta-analysis of 80 years of research. *Educational Measurement: Issues and Practice*, *24*(2), 3–13. https://doi.org/10.1111/j.1745-3992.2005.00006.x

- Roediger, H. L., & Marsh, E. J. (2005). The positive and negative consequences of multiple-choice testing. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, *31*(5), 1155–1159. https://doi.org/10.1037/0278-7393.31.5.1155

- Rohrer, D., Dedrick, R. F., Hartwig, M. K., & Cheung, C.-N. (2020). A randomized controlled trial of interleaved mathematics practice. *Journal of Educational Psychology*, *112*(1), 40–52. https://doi.org/10.1037/edu0000367

- Schwartz, D. L., & Bransford, J. D. (1998). A time for telling. *Cognition and Instruction*, *16*(4), 475–522. https://doi.org/10.1207/s1532690xci1604_4

- Shi, M., et al. (2026). Tackling the root of misinformation by teaching laypeople about logical fallacies via Socratic questioning and critical argumentation. *arXiv*. https://arxiv.org/abs/2606.01020

- Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works: Evidence for productive failure. *Review of Educational Research*, *91*(5), 761–798. https://doi.org/10.3102/00346543211019105

- Soderstrom, N. C., & Bjork, R. A. (2015). Learning versus performance: An integrative review. *Perspectives on Psychological Science*, *10*(2), 176–199. https://doi.org/10.1177/1745691615569000

- St. Hilaire, K. J., Chan, J. C. K., & Ahn, D. (2024). Guessing as a learning intervention: A meta-analytic review of the prequestion effect. *Psychonomic Bulletin & Review*, *31*(2), 411–441. https://doi.org/10.3758/s13423-023-02353-8

- Taylor, A., Sanson, M., Burnell, R., Wade, K. A., & Garry, M. (2020). Disfluent difficulties are not my-ai-teacherble difficulties: The (lack of) effect of Sans Forgetica on memory. *Memory*, *28*(7), 850–857. https://doi.org/10.1080/09658211.2020.1758726

- van Loon, M. H., Dunlosky, J., van Gog, T., van Merriënboer, J. J. G., & de Bruin, A. B. H. (2015). Refutations in science texts lead to hypercorrection of misconceptions held with high confidence. *Contemporary Educational Psychology*, *42*, 39–48. https://doi.org/10.1016/j.cedpsych.2015.04.003

- VanLehn, K. (2011). The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems. *Educational Psychologist*, *46*(4), 197–221. https://doi.org/10.1080/00461520.2011.611369

- Wang, R. E., Ribeiro, A. T., Robinson, C. D., Loeb, S., & Demszky, D. (2024). Tutor CoPilot: A human-AI approach for scaling real-time expertise. *arXiv*. https://arxiv.org/abs/2410.03017

- Yang, C., Luo, L., Vadillo, M. A., Yu, R., & Shanks, D. R. (2021). Testing (quizzing) boosts classroom learning: A systematic and meta-analytic review. *Psychological Bulletin*, *147*(4), 399–435. https://doi.org/10.1037/bul0000309

- Yasir, T., Tithi, S. D., Tabarsi, B. T., et al. (2026). When verification hurts: Asymmetric effects of multi-agent feedback in logic proof tutoring. *arXiv*. https://arxiv.org/abs/2603.27076

- Ye, J., Su, J., & Cao, Y. (2022). A stochastic shortest path algorithm for optimizing spaced repetition scheduling. In *Proceedings of the 28th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD 2022)* (pp. 4381–4390). ACM. https://doi.org/10.1145/3534678.3539081

</details>
