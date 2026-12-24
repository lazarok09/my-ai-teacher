# Arquitetura Técnica — `my-ai-teacher`

## Visão Geral

O sistema é um pacote Python 3.12 autossuficiente (**biblioteca padrão apenas**, zero dependências externas em runtime) organizado em camadas desacopladas:

```text
my-ai-teacher/
├── src/my_ai_teacher/
│   ├── fsrs.py         # Motor FSRS-5 (DSR: Difficulty, Stability, Retrievability)
│   ├── db.py           # SQLite WAL: topics, facts, concepts, prereqs, cards, attempts, quiz_items, lessons, chat_messages
│   ├── gate.py         # Validadores determinísticos (DAG, grounding >=2 fontes, promoção, schema de quiz)
│   ├── mcp_server.py   # Servidor MCP JSON-RPC 2.0 sobre stdio (zero dependências)
│   ├── tutor_bridge.py # Ponte headless entre o Web Classroom e o Antigravity CLI (`agy -p`)
│   ├── server.py       # HTTP server local (127.0.0.1 only, proteção CSRF em POST) + API JSON
│   ├── web_ui.py       # UI Web Classroom (Aulas I-PS, Tutor MCP, Trilha B Quiz, Trilha A FSRS, EN/PT-BR)
│   └── cli.py          # Interface CLI usada pelo usuário e pelas skills de harness
├── tests/              # Suíte unittest (FSRS math, DAG/gates, decoupling, HTTP/CSRF, MCP & Classroom, installer)
└── plugin/antigravity/
    ├── plugin.json     # Manifesto nativo do plugin Antigravity
    ├── mcp_config.json # Registro stdio do servidor MCP `my-ai-teacher mcp`
    └── skills/my-ai-teacher/
        ├── SKILL.md
        ├── references/
        │   ├── rubrics.md
        │   └── quiz-guidelines.md
        └── scripts/my-ai-teacher
```

## Esquema SQLite (Fonte Única de Verdade)

Armazenado por padrão em `~/.local/share/my-ai-teacher/tutor.db` (sobrescrevível por `MY_AI_TEACHER_DB` ou `--db`), sempre com `PRAGMA journal_mode=WAL` e `PRAGMA foreign_keys=ON`:

1. **`topics`**: `id`, `slug` (único), `title`, `mode` (`technical` | `general` | `exam_enem`), `created_at`.
2. **`facts`**: ancoragem curricular da Fase 0 (`topic_id`, `source`, `claim`, `url_or_ref`, `created_at`). O gate determinístico (`require_valid_dag`) exige **≥2 fontes distintas** e grafo acíclico antes de permitir criação de aulas, chat do tutor, flashcards, questões de quiz ou promoção de estágio.
3. **`concepts`**: nós do DAG (`topic_id`, `slug`, `title`, `stage`, `needs_review`, `confusable_group`, `auto_explain_streak`, `retest_due_at`, `tutor_conversation_id`, `counterintuitive`, `ps_i_turns`, `updated_at`).
   - Estágios válidos: `unseen` → `mapped` → `guided` → `transfer_1` → `mastered`.
   - `auto_explain_streak >= 2` ativa `auto_explain_faded = True`, colapsando o prompt de autoexplicação no Web Classroom e sinalizando o tutor contra *Expertise Reversal*.
   - `counterintuitive = 1` habilita *Productive Failure* seletivo (PS-I) quando todos os pré-requisitos estão em `transfer_1`/`mastered`, com teto rígido de `ps_i_turns < 2`.
   - `tutor_conversation_id` mantém o histórico do tutor escopado por conceito.
4. **`concept_prereqs`**: arestas do DAG (`concept_id`, `prereq_id`). Auto-laços são bloqueados em `add_prereq`; DFS 3-cores em `validate_dag` impede ciclos e órfãos.
5. **`cards` (Trilha A — FSRS-5 puro)**: prompts atômicos **fixos** (`concept_id`, `front`, `back`, `stability`, `difficulty`, `reps`, `lapses`, `state`, `last_review`, `due_at`).
   - Atualizado **somente** por revisões da Trilha A (`review-card`, `my_ai_teacher_review_card` ou `/api/review`), preservando a estacionariedade matemática de $D, S, R$.
6. **`attempts` (Trilha B — Construtiva / Transferência / Quiz / Retest)**: registro histórico imutável (`concept_id`, `track`, `prompt`, `user_answer_verbatim`, `passed`, `confidence`, `failure_note`, `created_at`).
   - `confidence` ∈ `{guess, unsure, sure}`.
   - Erro com `confidence = 'sure'` marca `needs_review = 1` e `retest_due_at = now + 24h` (proteção contra recaída pós-hipercorreção, Butler et al. 2011). Acertos antes de `retest_due_at` não liberam o bloqueio precocemente; acertos não-chute em `now >= retest_due_at` (via CLI/MCP ou quiz no Web Classroom) limpam `retest_due_at` e `needs_review`.
   - Acerto com `confidence = 'guess'` **não conta** como transferência limpa para promoção de maestria.
   - `validate_concept_promotion` avalia **todos** os registros em `attempts` (sem truncamento por limite de linhas).
7. **`quiz_items` (Trilha B — Quiz Refutacional Localhost)**: questões validadas (`concept_id`, `question`, `options_json`, `correct_index`, `refutations_json`, `explanation`, `exam_mode`, `interleaved_tag`, `created_at`).
   - Modo padrão exige **3 opções** (`Rodriguez 2005`). Modo `exam_enem` exige **5 opções**.
   - `refutations_json` exige uma refutação explícita não-vazia para **cada distrator** (feedback imediato obrigatório — Butler & Roediger 2008).
   - Modo intercalado (`?interleaved=1`) exclui conceitos `unseen`, filtra por clusters confundíveis e **mistura ativamente em round-robin** entre conceitos distintos.
8. **`lessons` (Web Classroom — Aulas Estruturadas I-PS)**: `concept_id` (único), `mental_map`, `worked_example_title`, `worked_example_code`, `worked_example_walkthrough`, `self_explain_prompt`, `practice_prompt`, `contrastive_note`, `updated_at`.
9. **`chat_messages` (Web Classroom — Histórico do Tutor)**: `concept_id`, `role` (`user` | `tutor` | `system`), `content`, `confidence`, `created_at`.

## Motor FSRS-5 (`fsrs.py`)

Implementação pura em Python das equações FSRS-5 (Ye et al. / `open-spaced-repetition`) com os 19 pesos padrão (`w[0..18]`) e retenção alvo padrão $R_t = 0.90$:
- Curva de esquecimento: $R(t, S) = \left(1 + \frac{19}{81} \cdot \frac{t}{S}\right)^{-0.5}$ (fator $F = 19/81$, decaimento $C = -0.5$).
- Intervalo ótimo para retenção alvo $R_t$: $I(S, R_t) = \frac{S}{F}\left(R_t^{1/C} - 1\right)$.
- Atualização de Dificuldade $D \in [1, 10]$ com amortecimento linear e reversão à média em direção a $D_0(4)$, eliminando *Ease Hell*.
- Revisões no mesmo dia (`elapsed < 1.0`) aplicam a fórmula de curto prazo $S' = S \cdot e^{w_{17}(G - 3 + w_{18})}$ para todas as notas (incluindo `Again`), com piso $\max(S', S)$ para `Good`/`Easy`.
- Cards novos (`reps == 0`) avaliados como `Again` entram em `state = "learning"` sem incrementar `lapses` (lapsos contam apenas esquecimento de cards em `review`).

## Integração com Antigravity CLI, MCP & Servidor Localhost

O plugin vive em `plugin/antigravity/` e é instalado via symlink em `~/.gemini/config/plugins/my-ai-teacher`:
- **Zero poluição em tarefas de código:** nenhuma regra `always_on` pesada; todo o comportamento fica encapsulado em `skills/my-ai-teacher/SKILL.md` (carregado sob demanda por *progressive disclosure*).
- **MCP Stdio Zero-Dependência (`my-ai-teacher mcp`):** registrado em `plugin/antigravity/mcp_config.json`, expondo tools para Fase 0 (`my_ai_teacher_init_topic`, `my_ai_teacher_add_fact`, `my_ai_teacher_add_concept`, `my_ai_teacher_validate_dag`), Web Classroom (`my_ai_teacher_open`, `my_ai_teacher_status`, `my_ai_teacher_concept_detail`, `my_ai_teacher_save_lesson`, `my_ai_teacher_chat_history`, `my_ai_teacher_reply_chat`), Trilha B (`my_ai_teacher_save_quiz_item`, `my_ai_teacher_log_attempt`, `my_ai_teacher_promote_concept`) e Trilha A (`my_ai_teacher_add_card`, `my_ai_teacher_due_cards`, `my_ai_teacher_review_card`).
- **UI Localhost (`my-ai-teacher serve --port 8765`):** liga exclusivamente em `127.0.0.1`/`localhost` e aplica proteção CSRF em todos os `POST` (`Content-Type: application/json`, validação estrita de `Host`, `Origin` e `Sec-Fetch-Site`), expondo:
  - `GET /` — Web Classroom interativo (Mapa de Conceitos + Aulas I-PS + Chat Tutor MCP + Trilha B Quiz + Trilha A FSRS + alternância EN/PT-BR).
  - `GET /api/status` — resumo global de tópicos, conceitos, contagem exata de cards vencidos e alertas de re-teste (`retest_ready`).
  - `GET /api/concept` — detalhe completo de um conceito (aula, fatos, tentativas, chat, flags `auto_explain_faded` e `ps_i_eligible`).
  - `POST /api/lesson` — persiste aula estruturada I-PS (validando Fase 0 DAG).
  - `POST /api/lesson/generate` — gera aula estruturada + questões refutacionais via `agy` (respeitando `lang` e `exam_mode`).
  - `POST /api/chat` — envia turno ao Tutor Antigravity (`agy -p --output-format json --conversation <id>`) sem tocar na Trilha A FSRS.
  - `GET /api/due` — fila de cards FSRS vencidos (Trilha A).
  - `POST /api/review` — grava revisão FSRS (`rating: 1..4`) direto no SQLite.
  - `GET /api/quiz` — lista questões disponíveis sem vazar gabarito (suporta `?topic=`, `?concept=` e `?interleaved=1` com mistura round-robin).
  - `POST /api/quiz-answer` — avalia resposta, retorna refutação imediata, detecta chute (`guess`) ou erro de alta confiança (`sure`), limpa re-teste após 24h (`retest_cleared`) e persiste em `attempts`.
