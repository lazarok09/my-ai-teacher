# Registro de Decisões — Duas Rodadas de Red-Team Adversarial (ADRs)

Este documento registra exatamente **o que foi proposto inicialmente, o que quebrou nas duas auditorias adversariais independentes e qual decisão final entrou no código**. O objetivo é impedir que ideias sedutoras mas empiricamente quebradas voltem para o projeto no futuro.

---

## Rodada 1 — Auditoria de Arquitetura & Ciência da Aprendizagem

### ADR-01: Rejeitar `tutor-mcp` (70 tools) + `.supertutor/` (split-brain) → CLI Python Local Único (`SQLite` WAL)
* **Proposta original:** Compor `ArnaudGuiovanna/tutor-mcp` (MCP server) + `cskwork/supertutor-skill` (vault JSON).
* **Falhas encontradas:**
  1. **Split-brain:** dois bancos de estado independentes (SQLite do MCP vs. `.supertutor/*.json`) divergem em poucos turnos.
  2. **Bloat global:** `tutor-mcp` registra ~70–71 tools MCP, degradando seleção de ferramentas no Antigravity.
  3. **Supply-chain:** distribuição padrão via `curl | sh` de binário solo sem auditoria.
* **Decisão final:** Um único pacote Python 3.12 stdlib-only (`my-ai-teacher`) com banco SQLite WAL local (`~/.local/share/my-ai-teacher/tutor.db`), zero dependências externas e 100% auditável.

### ADR-02: Rejeitar Subagente Verifier por Turno → Critic Apenas nas Fronteiras (Mesmo Nível de Modelo)
* **Proposta original:** Rodar subagente `flash` em *todo* turno para checar resposta vazada e sycophancy.
* **Falhas encontradas:**
  1. **Latência catastrófica:** `invoke_subagent` abre conversa assíncrona fria → 4–6 chamadas sequenciais (30–90s por turno).
  2. **Paradoxo do Juiz Mais Fraco + evidência direta:** **Yasir et al. (2026, arXiv:2603.27076)** provaram que loops de verificação degradam tutores fortes em **4–6 pontos percentuais**.
  3. **Citação corrigida:** `LFTutor` (Shi et al., maio/2026) é um tutor de falácias lógicas, não um verificador genérico.
* **Decisão final:** Turnos normais = **1 única chamada rápida**. Subagente crítico (usando o mesmo nível de modelo, nunca mais fraco) roda **no máximo 2 vezes por módulo**: auditoria do DAG da Fase 0 e fechamento de módulo (*Mastery Gate*).

### ADR-03: Rejeitar *Productive Failure* Universal → I-PS Padrão para Iniciantes + PS-I Seletivo
* **Proposta original:** Começar *todo* conceito novo com problema difícil sem explicação prévia.
* **Falhas encontradas:** Viola Carga Cognitiva (Kirschner, Sweller & Clark, 2006), Ashman, Kalyuga & Sweller (2020) e as próprias condições de contorno de Sinha & Kapur (2021): iniciantes sem esquema prévio afundam em tentativa improdutiva.
* **Decisão final:** Padrão para conceito novo = **I-PS** (mapa mental curto → exemplo resolvido → 1 autoexplicação verificada → prática com *fading*). **PS-I** só com pré-requisitos dominados e conceito contraintuitivo (máx. 2 turnos), mais comando `/example` contra fadiga socrática.

### ADR-04: Rejeitar BKT sobre Chat Livre → Escada Observável de 5 Estágios
* **Proposta original:** Alimentar Bayesian Knowledge Tracing com notas subjetivas de conversa aberta.
* **Falhas encontradas:** BKT requer itens binários calibrados $(P(L_0), P(T), P(G), P(S))$; notas de LLM em texto aberto criam precisão matemática falsa.
* **Decisão final:** Escada explícita e auditável (`unseen → mapped → guided → transfer_1 → mastered`) ancorada em evidência observável (execução de código/`sympy`/transferências sem ajuda).

### ADR-05: Proibir DAG Inventado "da Cabeça" → Fase 0 Ancorada em ≥2 Fontes Reais
* **Proposta original:** Deixar o LLM gerar o grafo de pré-requisitos puramente da memória paramétrica.
* **Falhas encontradas:** Contraria Kestin et al. (2025) (Harvard PS2 Pal usou roteiros de professores); gera arestas invertidas e pontos cegos indetectáveis para o iniciante.
* **Decisão final:** `validate-dag` bloqueia início de estudo se houver ciclos, pré-requisitos órfãos ou **menos de 2 fontes autoritativas distintas** registradas na tabela `facts`.

---

## Rodada 2 — Auditoria de Psicometria, Simulados HTML e Over-Engineering

### ADR-06: Desacoplar FSRS (Trilha A) de Transferência/Quizzes Inéditos (Trilha B)
* **Proposta anterior:** Fazer o FSRS agendar o conceito e gerar uma questão isomórfica nova a cada revisão.
* **Falha encontrada:** **Contradição matemática no modelo DSR do FSRS.** O FSRS assume dificuldade estacionária de um mesmo item. Questões novas não calibradas injetam ruído $\Delta D_{\text{item}}$ que corrompe $D$ e $S$.
* **Decisão final:**
  * **Trilha A (`cards`):** FSRS-5 puro **exclusivamente** em prompts atômicos fixos.
  * **Trilha B (`attempts` + `quiz_items`):** transferência construtiva e quizzes intercalados **nunca** escrevem diretamente nas curvas $D/S$ da Trilha A (falhas na Trilha B apenas sinalizam `needs_review` no conceito).

### ADR-07: Rejeitar ENEM 5-Opções / Two-Tier Padrão + "Solver Cego" + Linter ±15%
* **Proposta anterior:** Gerar simulados HTML com 5 opções + Two-Tier + linter rígido de tamanho ±15% + filtro de "solver cego".
* **Falhas encontradas:**
  1. **Roediger & Marsh (2005) + Rodriguez (2005):** 5 opções maximizam *Negative Testing Effect* (implantação de memórias falsas); **3 opções** são psicometricamente ótimas.
  2. **LookAlike (2025) / DiVERT (EMNLP 2024):** LLMs acertam só ~51,6% em distratores e sofrem duplo gabarito e vazamento entre camadas no Two-Tier (Caleon & Subramaniam, 2010).
  3. **Balepur et al. (ACL 2024):** "solver cego" acerta até +33pp por inferência abdutiva + conhecimento prévio, descartando boas questões em massa.
* **Decisão final:**
  * Prática **construtiva** (código/resposta aberta) é o padrão.
  * No modo quiz: **3 opções por padrão** (`standard`), permitindo **5 opções apenas quando o tópico é explicitamente `exam_enem`** (onde o formato da prova é o próprio construto).
  * **Feedback refutacional imediato após cada item** (obrigatório no schema — Butler & Roediger, 2008).

### ADR-08: Rejeitar HTML Estático `file://` → Micro-Servidor `127.0.0.1` Gravando Direto no SQLite
* **Proposta anterior:** Gerar `.html` offline e importar JSON de volta manualmente na CLI.
* **Falha encontrada:** Sandbox `file://` bloqueia escrita em SQLite; atrito manual de export/import mata aderência em <14 dias.
* **Decisão final:** `my-ai-teacher serve` sobe um servidor Python stdlib estritamente em `127.0.0.1` que renderiza a UI interativa e persiste revisões FSRS e respostas de quiz diretamente no SQLite.

### ADR-09: Qualificar Interleaving, Autoexplicação, Confiança e Log de Erros
* **Interleaving** (Brunmair & Richter, 2019: $g = 0.42$, palavras $g = -0.39$): restrito a conceitos **já adquiridos e confundíveis entre si** (nunca na 1ª exposição ou vocabulário).
* **Autoexplicação** (Bisra et al., 2018): 1 pergunta verificada na hora com **fade-out automático** após 2 acertos seguidos (evita *Expertise Reversal*).
* **Confiança** (Butler, Fazio & Marsh, 2011; van Loon et al., 2015): **3 botões (`guess` / `unsure` / `sure`)**; erro com `sure` exibe explicação refutacional e marca `retest_due_at` em intervalo curto (24h) para prevenir recaída da misconcepção.
* **Log de erros** (MRBench / MathTutorBench): salva a **resposta errada verbatim** + nota curta legível; proibida retroalimentação cega de taxonomia inventada pelo LLM em geradores automáticos de distratores.
