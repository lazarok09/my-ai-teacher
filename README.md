# desira

**DESIRA** (*Desirable-Difficulty-Aligned AI Tutoring*) — um framework pessoal de aprendizagem **baseado em evidência empírica e auditado por duas rodadas de red-team**, projetado para plugar em agentes como **Antigravity CLI (Gemini Neon)**, Claude Code ou Codex — sem overengineering, sem dependência externa em Python e sem "efeito muleta" de chat comum.

## Por que este projeto existe

Estudos controlados (RCTs) mostram um contraste duro:
- **Chat comum com LLM atrapalha o aprendizado:** em experimento com ~1.000 alunos (Bastani et al., *PNAS*), GPT-4 sem guardrails aumentou a nota durante a prática (+48%), mas fez os alunos irem **17% pior** na prova sem ajuda.
- **Tutor com estrutura pedagógica real funciona:** o tutor customizado de Harvard (*PS2 Pal*, Kestin et al., *Scientific Reports* 2025) mais que **dobrou o ganho de aprendizado** em menos tempo — mas *apenas* porque tinha currículo ancorado, passo a passo sem entregar solução pronta e checagem ativa.

Este repositório consolida o que **sobreviveu** à revisão de papers (2001–2026) **e** a duas auditorias adversariais implacáveis ([docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) e [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md)).

## Arquitetura (4 peças enxutas)

1. **Currículo Ancorado (Fase 0):** antes de ensinar qualquer tema do zero, o tutor ancora o grafo de pré-requisitos (DAG) em **≥2 fontes autoritativas** (`facts` table), com validação determinística de ciclos/órfãos.
2. **Tutor no CLI com andaime que desaparece (*fading*):**
   - Conceito novo (iniciante) → **I-PS**: mapa mental curto → exemplo resolvido → **1 pergunta verificada de autoexplicação** (desliga após 2 acertos, respeitando *Expertise Reversal*).
   - **Productive Failure (PS-I)** apenas quando pré-requisitos já estão dominados e o conceito é contraintuitivo (máx. 2 turnos).
   - **Casos Contrastantes** sob demanda em pares clássicos de confusão.
   - **Critic via subagente** (no mesmo nível do modelo, nunca modelo mais fraco) **apenas nas fronteiras**: auditoria do currículo e fechamento de módulo.
3. **Banco único local (`SQLite` WAL) com 2 trilhas matematicamente separadas:**
   - **Trilha A (`cards` + FSRS-5 puro):** cards atômicos *fixos* (<10 min/dia) para preservar a matemática estacionária de Dificuldade ($D$), Estabilidade ($S$) e Recuperabilidade ($R$).
   - **Trilha B (`attempts` + `quiz_items`):** prática construtiva (código, explicação aberta, transferência) e interleaving seletivo apenas entre conceitos já adquiridos e confundíveis — falhar aqui sinaliza revisão sem corromper o FSRS.
4. **UI Web Local (`127.0.0.1`):**
   - Servidor Python stdlib zero-dependência que lê/grava direto no SQLite (sem export/import manual de JSON).
   - **Trilha A (Revisão FSRS)** + **Trilha B (Quiz diagnóstico)**: padrão de **3 opções** (Rodriguez 2005) ou **5 opções** no modo literal de prova (`exam_enem`), **3 botões de confiança (`Chute / Dúvida / Certeza`)** e **feedback refutacional imediato** após cada item (combatendo o *Negative Testing Effect* de Roediger & Marsh 2005 e a recaída de Butler et al. 2011).

## Quickstart

### 1. Rodar testes
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

### 2. Usar a CLI diretamente
```bash
# Criar um tópico ancorado em fontes reais
desira init-topic --slug distributed-systems --title "Distributed Systems" --mode technical

# Registrar >= 2 fontes autoritativas (exigido pelo gate do currículo)
desira add-fact --topic distributed-systems --source "DDIA (Kleppmann) Ch. 5-9" --claim "Replication and consensus fundamentals"
desira add-fact --topic distributed-systems --source "MIT 6.5840 Syllabus" --claim "Raft, Raft persistence, linearizability"

# Adicionar conceitos com pré-requisitos e validar o DAG
desira add-concept --topic distributed-systems --slug clocks --title "Logical Clocks (Lamport)"
desira add-concept --topic distributed-systems --slug raft --title "Raft Consensus" --prereq clocks
desira validate-dag --topic distributed-systems

# Abrir o painel web local (FSRS + Quiz diagnóstico gravando direto no SQLite)
desira serve --port 8765
```

### 3. Replicação 1-comando em qualquer harness (self-sufficient)

Este repositório é **100% autocontido** (Python 3.12 stdlib-only, sem dependências externas). Para replicar em outra máquina ou outro harness (Linux, WSL ou macOS):

```bash
git clone <url-do-repo> ~/github/desira
cd ~/github/desira

# Escolha o harness (ou `all` para instalar em todos de uma vez):
./install.sh --target antigravity   # ~/.gemini/config/plugins/desira + CLI + SQLite
./install.sh --target claude        # ~/.claude/skills/desira + CLI + SQLite
./install.sh --target cursor        # ~/.cursor/skills/desira + CLI + SQLite
./install.sh --target agents        # ~/.agents/skills/desira (Codex / OpenCode / Gemini CLI)
./install.sh --target all           # Todos os harnesses acima + CLI + SQLite

# Desinstalar symlinks (preserva seu banco SQLite em ~/.local/share/desira/tutor.db):
./install.sh --uninstall
```

A skill `desira` usa **progressive disclosure** — ela não polui suas conversas normais de código e só ativa quando você pede para estudar/aprender um assunto ou rodar revisões/simulados.

## Documentação & Spec-Driven Development

- [specs/README.md](specs/README.md) — Índice **Spec-Driven** e matriz de rastreabilidade (`Paper → Spec → Código → Teste`):
  - [SPEC-001](specs/SPEC-001-grounded-curriculum-dag.md) — Grounded Curriculum DAG & Phase 0 Audit
  - [SPEC-002](specs/SPEC-002-adaptive-scaffolding-loop.md) — Adaptive I-PS/PS-I Scaffolding & Boundary Critics
  - [SPEC-003](specs/SPEC-003-decoupled-two-track-memory.md) — Decoupled Two-Track Memory (FSRS-5 vs. Constructive Transfer)
  - [SPEC-004](specs/SPEC-004-refutational-assessment-ui.md) — Localhost Refutational Assessment & Selective Interleaving UI
  - [SPEC-005](specs/SPEC-005-multi-harness-portability.md) — Self-Sufficient Packaging & Multi-Harness Replication
- [docs/REFERENCES.md](docs/REFERENCES.md) — **Índice completo em inglês** com links verificados (DOI / arXiv / GitHub) de todos os papers (incluindo Bjork & Bjork, Harvard, Wharton, DeepMind, Stanford, psicometria) e repos de referência.
- [docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) — Síntese em português dos papers, RCTs, tamanhos de efeito e psicometria.
- [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md) — Registro completo das duas auditorias adversariais (o que foi rejeitado, por quê, e quais condições de contorno salvamos).
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Esquema SQLite, equações FSRS-5, contratos CLI/HTTP e integração com o plugin.

## Referências (ABNT NBR 6023)

Todas as referências empíricas que fundamentam o projeto — incluindo os estudos de suporte e as evidências de contorno/divergência que motivaram as decisões de red-team em [docs/RESEARCH_SYNTHESIS.md](docs/RESEARCH_SYNTHESIS.md) e [docs/RED_TEAM_DECISIONS.md](docs/RED_TEAM_DECISIONS.md):

- ALFIERI, Louis; NOKES-MALACH, Timothy J.; SCHUNN, Christian D. Learning through case comparisons: a meta-analytic review. **Educational Psychologist**, v. 48, n. 2, p. 87-113, 2013. Disponível em: <https://doi.org/10.1080/00461520.2013.775712>. Acesso em: 19 dez. 2026.

- ASHMAN, Greg; KALYUGA, Slava; SWELLER, John. Problem-solving or explicit instruction: which should go first when element interactivity is high? **Educational Psychology Review**, v. 32, n. 1, p. 229-247, 2020. Disponível em: <https://doi.org/10.1007/s10648-019-09500-5>. Acesso em: 19 dez. 2026.

- BALEPUR, Nishant; RAVICHANDER, Abhilasha; RUDINGER, Rachel. Artifacts or abduction: how do LLMs answer multiple-choice questions without the question? In: ANNUAL MEETING OF THE ASSOCIATION FOR COMPUTATIONAL LINGUISTICS (ACL), 62., 2024. **Proceedings** [...]. Association for Computational Linguistics, 2024. v. 1. Disponível em: <https://doi.org/10.18653/v1/2024.acl-long.555>. Acesso em: 19 dez. 2026.

- BASTANI, Hamsa *et al*. Generative AI without guardrails can harm learning: evidence from high school mathematics. **Proceedings of the National Academy of Sciences (PNAS)**, v. 122, n. 26, 2025. Disponível em: <https://doi.org/10.1073/pnas.2422633122>. Acesso em: 19 dez. 2026.

- BISRA, Kiran *et al*. Inducing self-explanation: a meta-analysis. **Educational Psychology Review**, v. 30, n. 3, p. 703-725, 2018. Disponível em: <https://doi.org/10.1007/s10648-018-9434-x>. Acesso em: 19 dez. 2026.

- BRUNMAIR, Matthias; RICHTER, Tobias. Similarity matters: a meta-analysis of interleaved learning and its moderators. **Psychological Bulletin**, v. 145, n. 11, p. 1029-1052, 2019. Disponível em: <https://doi.org/10.1037/bul0000209>. Acesso em: 19 dez. 2026.

- BUTLER, Andrew C.; FAZIO, Lisa K.; MARSH, Elizabeth J. The hypercorrection effect persists over a week, but high-confidence errors return. **Psychonomic Bulletin & Review**, v. 18, n. 6, p. 1238-1244, 2011. Disponível em: <https://doi.org/10.3758/s13423-011-0173-y>. Acesso em: 19 dez. 2026.

- BUTLER, Andrew C.; ROEDIGER, Henry L. Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing. **Memory & Cognition**, v. 36, n. 3, p. 604-616, 2008. Disponível em: <https://doi.org/10.3758/MC.36.3.604>. Acesso em: 19 dez. 2026.

- BUTTERFIELD, Brady; METCALFE, Janet. Errors committed with high confidence are hypercorrected. **Journal of Experimental Psychology: Learning, Memory, and Cognition**, v. 27, n. 6, p. 1491-1494, 2001. Disponível em: <https://doi.org/10.1037/0278-7393.27.6.1491>. Acesso em: 19 dez. 2026.

- BUTTERFIELD, Brady; METCALFE, Janet. The correction of errors committed with high confidence. **Metacognition and Learning**, v. 1, n. 2, p. 107-114, 2006. Disponível em: <https://doi.org/10.1007/s11409-006-9022-9>. Acesso em: 19 dez. 2026.

- CALEON, Imelda S.; SUBRAMANIAM, R. Development and application of a three-tier diagnostic test to assess secondary students' understanding of waves. **International Journal of Science Education**, v. 32, n. 7, p. 939-961, 2010. Disponível em: <https://doi.org/10.1080/09500690902890130>. Acesso em: 19 dez. 2026.

- CARVALHO, Paulo F.; GOLDSTONE, Robert L. Putting category learning in order: category structure and temporal arrangement affect the benefit of interleaved over blocked study. **Memory & Cognition**, v. 42, n. 3, p. 481-495, 2014. Disponível em: <https://doi.org/10.3758/s13421-013-0371-0>. Acesso em: 19 dez. 2026.

- CHI, Michelene T. H. *et al*. Self-explanations: how students study and use examples in learning to solve problems. **Cognitive Science**, v. 13, n. 2, p. 145-182, 1989. Disponível em: <https://doi.org/10.1016/0364-0213(89)90002-5>. Acesso em: 19 dez. 2026.

- CHI, Michelene T. H.; WYLIE, Ruth. The ICAP framework: linking cognitive engagement to active learning outcomes. **Educational Psychologist**, v. 49, n. 4, p. 219-243, 2014. Disponível em: <https://doi.org/10.1080/00461520.2014.965823>. Acesso em: 19 dez. 2026.

- DONOGHUE, Gregory M.; HATTIE, John A. C. A meta-analysis of ten learning techniques. **Frontiers in Education**, v. 6, art. 581216, 2021. Disponível em: <https://doi.org/10.3389/feduc.2021.581216>. Acesso em: 19 dez. 2026.

- DUNLOSKY, John *et al*. Improving students' learning with effective learning techniques: promising directions from cognitive and educational psychology. **Psychological Science in the Public Interest**, v. 14, n. 1, p. 4-58, 2013. Disponível em: <https://doi.org/10.1177/1529100612453266>. Acesso em: 19 dez. 2026.

- FERNANDEZ, Nigel *et al*. DiVERT: distractor generation with variational errors represented as text for math multiple-choice questions. In: CONFERENCE ON EMPIRICAL METHODS IN NATURAL LANGUAGE PROCESSING (EMNLP), 2024. **Proceedings** [...]. Association for Computational Linguistics, 2024. p. 9063-9081. Disponível em: <https://doi.org/10.18653/v1/2024.emnlp-main.512>. Acesso em: 19 dez. 2026.

- KALYUGA, Slava. Expertise reversal effect and its implications for learner-tailored instruction. **Educational Psychology Review**, v. 19, p. 509-539, 2007. Disponível em: <https://doi.org/10.1007/s10648-007-9054-3>. Acesso em: 19 dez. 2026.

- KESTIN, Greg *et al*. AI tutoring outperforms in-class active learning: an RCT introducing a novel research-based design in an authentic educational setting. **Scientific Reports**, v. 15, art. 17458, 2025. Disponível em: <https://doi.org/10.1038/s41598-025-97652-6>. Acesso em: 19 dez. 2026.

- KIRSCHNER, Paul A.; SWELLER, John; CLARK, Richard E. Why minimal guidance during instruction does not work: an analysis of the failure of constructivist, discovery, problem-based, experiential, and inquiry-based teaching. **Educational Psychologist**, v. 41, n. 2, p. 75-86, 2006. Disponível em: <https://doi.org/10.1207/s15326985ep4102_1>. Acesso em: 19 dez. 2026.

- LEARNLM TEAM (Google). LearnLM: improving Gemini for learning. **arXiv**, 2024. Disponível em: <https://arxiv.org/abs/2412.16429>. Acesso em: 19 dez. 2026.

- LEARNLM TEAM (Google). Towards responsible development of generative AI for education: an evaluation-driven approach. **arXiv**, 2024. Disponível em: <https://arxiv.org/abs/2407.12687>. Acesso em: 19 dez. 2026.

- LIU, Rongxin *et al*. Teaching CS50 with AI: leveraging generative artificial intelligence in computer science education. In: ACM TECHNICAL SYMPOSIUM ON COMPUTER SCIENCE EDUCATION (SIGCSE), 55., 2024. **Proceedings** [...]. New York: ACM, 2024. Disponível em: <https://doi.org/10.1145/3626252.3630938>. Acesso em: 19 dez. 2026.

- LOON, Mariëtte H. van *et al*. Refutations in science texts lead to hypercorrection of misconceptions held with high confidence. **Contemporary Educational Psychology**, v. 42, p. 39-48, 2015. Disponível em: <https://doi.org/10.1016/j.cedpsych.2015.04.003>. Acesso em: 19 dez. 2026.

- MACINA, Jakub *et al*. MathTutorBench: a benchmark for measuring open-ended pedagogical capabilities of LLM tutors. In: CONFERENCE ON EMPIRICAL METHODS IN NATURAL LANGUAGE PROCESSING (EMNLP), 2025. **Proceedings** [...]. Association for Computational Linguistics, 2025. Disponível em: <https://doi.org/10.18653/v1/2025.emnlp-main.11>. Acesso em: 19 dez. 2026.

- MAURYA, Kaushal Kumar *et al*. Unifying AI tutor evaluation: an evaluation taxonomy for pedagogical ability assessment of LLM-powered AI tutors. In: ANNUAL CONFERENCE OF THE NATIONS OF THE AMERICAS CHAPTER OF THE ASSOCIATION FOR COMPUTATIONAL LINGUISTICS (NAACL), 2025. **Proceedings** [...]. Association for Computational Linguistics, 2025. Disponível em: <https://doi.org/10.18653/v1/2025.naacl-long.57>. Acesso em: 19 dez. 2026.

- PARIKH, Nisarg *et al*. LookAlike: consistent distractor generation in math MCQs. **arXiv**, 2025. Disponível em: <https://arxiv.org/abs/2505.01903>. Acesso em: 19 dez. 2026.

- RODRIGUEZ, Michael C. Three options are optimal for multiple-choice items: a meta-analysis of 80 years of research. **Educational Measurement: Issues and Practice**, v. 24, n. 2, p. 3-13, 2005. Disponível em: <https://doi.org/10.1111/j.1745-3992.2005.00006.x>. Acesso em: 19 dez. 2026.

- ROEDIGER, Henry L.; MARSH, Elizabeth J. The positive and negative consequences of multiple-choice testing. **Journal of Experimental Psychology: Learning, Memory, and Cognition**, v. 31, n. 5, p. 1155-1159, 2005. Disponível em: <https://doi.org/10.1037/0278-7393.31.5.1155>. Acesso em: 19 dez. 2026.

- ROHRER, Doug *et al*. A randomized controlled trial of interleaved mathematics practice. **Journal of Educational Psychology**, v. 112, n. 1, p. 40-52, 2020. Disponível em: <https://doi.org/10.1037/edu0000367>. Acesso em: 19 dez. 2026.

- SCHWARTZ, Daniel L.; BRANSFORD, John D. A time for telling. **Cognition and Instruction**, v. 16, n. 4, p. 475-522, 1998. Disponível em: <https://doi.org/10.1207/s1532690xci1604_4>. Acesso em: 19 dez. 2026.

- SHI, Minjing *et al*. Tackling the root of misinformation by teaching laypeople about logical fallacies via Socratic questioning and critical argumentation. **arXiv**, 2026. Disponível em: <https://arxiv.org/abs/2606.01020>. Acesso em: 19 dez. 2026.

- SINHA, Tanmay; KAPUR, Manu. When problem solving followed by instruction works: evidence for productive failure. **Review of Educational Research**, v. 91, n. 5, p. 761-798, 2021. Disponível em: <https://doi.org/10.3102/00346543211019105>. Acesso em: 19 dez. 2026.

- VANLEHN, Kurt. The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems. **Educational Psychologist**, v. 46, n. 4, p. 197-221, 2011. Disponível em: <https://doi.org/10.1080/00461520.2011.611369>. Acesso em: 19 dez. 2026.

- WANG, Rose E. *et al*. Tutor CoPilot: a human-AI approach for scaling real-time expertise. **arXiv**, 2024. Disponível em: <https://arxiv.org/abs/2410.03017>. Acesso em: 19 dez. 2026.

- YASIR, Tahreem *et al*. When verification hurts: asymmetric effects of multi-agent feedback in logic proof tutoring. **arXiv**, 2026. Disponível em: <https://arxiv.org/abs/2603.27076>. Acesso em: 19 dez. 2026.

- YE, Junyao; SU, Jingyong; CAO, Yilong. A stochastic shortest path algorithm for optimizing spaced repetition scheduling. In: ACM SIGKDD CONFERENCE ON KNOWLEDGE DISCOVERY AND DATA MINING (KDD), 28., 2022. **Proceedings** [...]. New York: ACM, 2022. p. 4381-4390. Disponível em: <https://doi.org/10.1145/3534678.3539081>. Acesso em: 19 dez. 2026.
