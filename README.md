# my-ai-teacher

`my-ai-teacher` is a local AI tutor that plugs into your coding agent to teach any topic with structured lessons, diagnostic quizzes, and spaced repetition.

Zero Python dependencies. Runs locally on `127.0.0.1` using your existing AI coding agent (**Antigravity**, Claude Code, Cursor, or Codex)—no extra API keys required.

![Local Web Classroom](docs/assets/classroom-dark.png)

## Why not just use AI chat?

| Standard AI Chat | `my-ai-teacher` |
| --- | --- |
| Hands out instant answers—feels fast, hurts recall (-17% on exams) | Teaches with worked examples, step-by-step hints, and active checks |
| Makes up outlines on the fly and loses context in long chats | Maps concepts in prerequisite order from real sources |
| Can't tell a lucky guess from a confident misconception | Tracks confidence, explains wrong answers, and retests misses 24h later |
| Zero follow-up once you close the tab | Schedules short daily reviews so concepts actually stick |
| Another cloud app or extra API keys to manage | Runs 100% locally with your existing coding agent |

## What's inside

### Local Tutor inside the Classroom

Chat with your local AI agent right next to the lesson. Keeps a dedicated thread per concept, renders Markdown and syntax-highlighted code, tracks your confidence, and supports `/example` for fresh worked examples.

![Local AI Tutor](docs/assets/tutor-chat-markdown.png)

### Refutational Quizzes & 24h Retests

Multiple-choice checks use 3 options by default (5 options for exam prep like `exam_enem`). You rate your confidence (`Guess`, `Unsure`, `Certain`) before seeing the answer; every wrong option explains *why* it fails, and confident misses automatically queue a 24-hour retest.

![Refutational Quiz](docs/assets/quiz-refutational.png)

### Isolated Spaced Repetition (FSRS-5)

Short daily flashcard reviews (≤ 10 min/day) scheduled with FSRS-5. Flashcards stay strictly separated from open tutor chats and transfer quizzes so struggling on hard practice never corrupts your memory schedule.

![FSRS-5 Spaced Repetition](docs/assets/fsrs-review.png)

## Install

Requires Python 3.12+.

```bash
git clone <repo-url> ~/github/my-ai-teacher
cd ~/github/my-ai-teacher

# Pick your coding agent (or `all`):
./install.sh --target antigravity   # Antigravity CLI
./install.sh --target claude        # Claude Code
./install.sh --target cursor        # Cursor
./install.sh --target agents        # Codex / OpenCode / Gemini CLI
./install.sh --target all           # All harnesses + CLI

# Remove symlinks (keeps your SQLite study DB intact):
./install.sh --uninstall
```

The installed skill stays silent during regular coding and activates when you ask to learn a topic, take a quiz, or review flashcards.

## Quickstart

Ask your coding agent to teach you any topic, or drive it from the CLI:

```bash
# 1. Create a topic backed by >= 2 real sources
my-ai-teacher init-topic --slug distributed-systems --title "Distributed Systems" --mode technical
my-ai-teacher add-fact --topic distributed-systems --source "DDIA (Kleppmann) Ch. 5-9" --claim "Replication and consensus fundamentals"
my-ai-teacher add-fact --topic distributed-systems --source "MIT 6.5840 Syllabus" --claim "Raft, Raft persistence, linearizability"

# 2. Add concepts with prerequisites and validate the graph
my-ai-teacher add-concept --topic distributed-systems --slug clocks --title "Logical Clocks (Lamport)"
my-ai-teacher add-concept --topic distributed-systems --slug raft --title "Raft Consensus" --prereq clocks
my-ai-teacher validate-dag --topic distributed-systems

# 3. Launch the local Web Classroom (http://127.0.0.1:8765)
my-ai-teacher serve --port 8765
```

Run the test suite:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Research & Docs

Built on empirical learning science—avoiding the unguarded LLM "crutch effect" ([Bastani et al., *PNAS*, 2025](https://doi.org/10.1073/pnas.2422633122)) and applying the structured scaffolding that doubled learning gains in randomized trials ([Kestin et al., *Sci. Reports*, 2025](https://doi.org/10.1038/s41598-025-97652-6)).

- [specs/README.md](specs/README.md) — Spec index & traceability matrix (`SPEC-001` through `SPEC-006`)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — SQLite schema, FSRS-5 math, CLI/HTTP contracts, and plugin wiring
- [docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) — Literature synthesis of RCTs and meta-analyses *(PT-BR)*
- [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md) — Both red-team audits and rejected anti-patterns
- [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) — Light/dark themes and syntax-highlighting palettes
- [docs/REFERENCES.md](docs/REFERENCES.md) — Full list of 45 cited papers and references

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

- Bjork, E. L., & Bjork, R. A. (2011). Making things hard on yourself, but in a good way: Creating desirable difficulties to enhance learning. In M. A. Gernsbacher, R. W. Pew, L. M. Hough, & J. R. Pomerantz (Eds.), *Psychology and the real world: Essays illustrating fundamental contributions to society* (pp. 56–64). Worth Publishers.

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

- Taylor, A., Sanson, M., Burnell, R., Wade, K. A., & Garry, M. (2020). Disfluent difficulties are not desirable difficulties: The (lack of) effect of Sans Forgetica on memory. *Memory*, *28*(7), 850–857. https://doi.org/10.1080/09658211.2020.1758726

- van Loon, M. H., Dunlosky, J., van Gog, T., van Merriënboer, J. J. G., & de Bruin, A. B. H. (2015). Refutations in science texts lead to hypercorrection of misconceptions held with high confidence. *Contemporary Educational Psychology*, *42*, 39–48. https://doi.org/10.1016/j.cedpsych.2015.04.003

- VanLehn, K. (2011). The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems. *Educational Psychologist*, *46*(4), 197–221. https://doi.org/10.1080/00461520.2011.611369

- Wang, R. E., Ribeiro, A. T., Robinson, C. D., Loeb, S., & Demszky, D. (2024). Tutor CoPilot: A human-AI approach for scaling real-time expertise. *arXiv*. https://arxiv.org/abs/2410.03017

- Yang, C., Luo, L., Vadillo, M. A., Yu, R., & Shanks, D. R. (2021). Testing (quizzing) boosts classroom learning: A systematic and meta-analytic review. *Psychological Bulletin*, *147*(4), 399–435. https://doi.org/10.1037/bul0000309

- Yasir, T., Tithi, S. D., Tabarsi, B. T., et al. (2026). When verification hurts: Asymmetric effects of multi-agent feedback in logic proof tutoring. *arXiv*. https://arxiv.org/abs/2603.27076

- Ye, J., Su, J., & Cao, Y. (2022). A stochastic shortest path algorithm for optimizing spaced repetition scheduling. In *Proceedings of the 28th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD 2022)* (pp. 4381–4390). ACM. https://doi.org/10.1145/3534678.3539081

</details>

---

Made with ❤️ by [lazarok09](https://github.com/lazarok09)
