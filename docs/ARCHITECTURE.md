# Arquitetura Técnica — `desira`

## Visão Geral

O sistema tem **4 peças enxutas**, todas rodando localmente em Python 3.12 (biblioteca padrão apenas, zero dependências externas em runtime):

```text
desira/
├── src/desira/
│   ├── fsrs.py        # Motor FSRS-5 (DSR: Difficulty, Stability, Retrievability)
│   ├── db.py          # SQLite WAL: topics, facts, concepts, prereqs, cards, attempts, quiz_items
│   ├── gate.py        # Validadores determinísticos (DAG, grounding, promoção, schema de quiz)
│   ├── server.py      # HTTP server local (127.0.0.1 only) com API JSON + persistência direta
│   ├── web_ui.py      # UI web single-page (Trilha A FSRS + Trilha B Quiz refutacional + painel)
│   └── cli.py         # Interface CLI usada pelo usuário e pela skill Antigravity
├── tests/             # Suíte unittest (FSRS math, DAG/gates, decoupling, HTTP API)
└── plugin/antigravity/
    ├── plugin.json    # Manifesto nativo do plugin Antigravity
    └── skills/desira/
        ├── SKILL.md
        ├── references/
        │   ├── rubrics.md
        │   └── quiz-guidelines.md
        └── scripts/desira
```

## Esquema SQLite (Fonte Única de Verdade)

Armazenado por padrão em `~/.local/share/desira/tutor.db` (sobrescrevível por `DESIRA_DB` ou `--db`), sempre com `PRAGMA journal_mode=WAL` e `PRAGMA foreign_keys=ON`:

1. **`topics`**: `id`, `slug` (único), `title`, `mode` (`technical` | `general` | `exam_enem`), `created_at`.
2. **`facts`**: ancoragem curricular da Fase 0 (`topic_id`, `source`, `claim`, `url_or_ref`, `created_at`). O gate exige **≥2 fontes distintas** antes de liberar o estudo.
3. **`concepts`**: nós do DAG (`topic_id`, `slug`, `title`, `stage`, `needs_review`, `confusable_group`, `auto_explain_streak`, `retest_due_at`, `updated_at`).
   - Estágios válidos: `unseen` → `mapped` → `guided` → `transfer_1` → `mastered`.
   - `auto_explain_streak >= 2` desliga prompts de autoexplicação naquele conceito (*fade-out* contra *Expertise Reversal*).
4. **`concept_prereqs`**: arestas do DAG (`concept_id`, `prereq_id`). Validação topológica determinística impede ciclos e nós órfãos.
5. **`cards` (Trilha A — FSRS-5 puro)**: prompts atômicos **fixos** (`concept_id`, `front`, `back`, `stability`, `difficulty`, `reps`, `lapses`, `state`, `last_review`, `due_at`).
   - Atualizado **somente** por revisões da Trilha A (`review-card` ou `/api/review`), preservando a estacionariedade matemática de $D, S, R$.
6. **`attempts` (Trilha B — Construtiva / Transferência / Quiz)**: registro histórico imutável (`concept_id`, `track`, `prompt`, `user_answer_verbatim`, `passed`, `confidence`, `failure_note`, `created_at`).
   - `confidence` ∈ `{guess, unsure, sure}`.
   - Erro com `confidence = 'sure'` marca `needs_review = 1` e `retest_due_at = now + 24h` (proteção contra recaída pós-hipercorreção, Butler et al. 2011).
   - Acerto com `confidence = 'guess'` **não conta** como transferência limpa para promoção de maestria.
7. **`quiz_items` (Trilha B — Quiz Refutacional Localhost)**: questões validadas (`concept_id`, `question`, `options_json`, `correct_index`, `refutations_json`, `explanation`, `exam_mode`, `interleaved_tag`, `created_at`).
   - Modo padrão exige **3 opções** (`Rodriguez 2005`). Modo `exam_enem` permite **5 opções**.
   - `refutations_json` exige uma refutação explícita não-vazia para **cada distrator** (feedback imediato obrigatório — Butler & Roediger 2008).

## Motor FSRS-5 (`fsrs.py`)

Implementação pura em Python das equações FSRS-5 (Ye et al.) com os 19 pesos padrão (`w[0..18]`) e retenção alvo padrão $R_t = 0.90$:
- Curva de esquecimento: $R(t, S) = \left(1 + \frac{19}{81} \cdot \frac{t}{S}\right)^{-0.5}$ (fator $F = 19/81$, decaimento $C = -0.5$).
- Intervalo ótimo para retenção alvo $R_t$: $I(S, R_t) = \frac{S}{F}\left(R_t^{1/C} - 1\right)$.
- Atualização de Dificuldade $D \in [1, 10]$ com reversão à média (*mean reversion*) em direção a $D_0(4)$, eliminando *Ease Hell*.
- Atualização de Estabilidade $S$ separada para recall bem-sucedido ($S'_r$) e lapso/esquecimento ($S'_f$).

## Integração com Antigravity CLI

O plugin vive em `plugin/antigravity/` e é instalado via symlink em `~/.gemini/config/plugins/desira`:
- **Zero poluição em tarefas de código:** nenhuma regra `always_on` pesada; todo o comportamento fica encapsulado em `skills/desira/SKILL.md` (carregado sob demanda por *progressive disclosure*).
- **Execução limpa de qualquer diretório:** o wrapper executável `scripts/desira` (e symlink em `~/.local/bin/desira`) aciona `src/desira` sem depender do `cwd`.
- **UI Localhost:** `desira serve --port 8765` liga exclusivamente em `127.0.0.1:8765`, expondo:
  - `GET /` — interface web interativa (Painel + Trilha A FSRS + Trilha B Quiz com confiança e feedback refutacional imediato).
  - `GET /api/status` — resumo de tópicos, conceitos, revisões vencidas e alertas de re-teste.
  - `GET /api/due` — fila de cards FSRS vencidos (Trilha A).
  - `POST /api/review` — grava revisão FSRS (`rating: 1..4`) direto no SQLite.
  - `GET /api/quiz` — lista questões disponíveis (suporta filtro por tópico ou modo intercalado apenas entre conceitos já vistos).
  - `POST /api/quiz-answer` — avalia resposta, retorna **refutação imediata** do distrator escolhido, detecta chute (`guess`) ou erro de alta confiança (`sure`), e persiste em `attempts` (sem corromper o FSRS).
