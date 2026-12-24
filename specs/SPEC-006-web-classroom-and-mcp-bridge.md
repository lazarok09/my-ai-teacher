# SPEC-006: Localhost Web Classroom, Structured Lessons & Antigravity MCP Bridge

- **Status:** Implemented (v1)
- **Empirical Anchors:** [`KESTIN-2025`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes), [`ASHMAN-2020`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`BISRA-2018`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`CHI-2014`](../docs/REFERENCES.md#3-cognitive-load-scaffolding-self-explanation--interleaving), [`YASIR-2026`](../docs/REFERENCES.md#2-llm-tutoring-rcts-pedagogical-alignment--failure-modes)
- **Implementation:** [db.py](../src/my_ai_teacher/db.py), [mcp_server.py](../src/my_ai_teacher/mcp_server.py), [tutor_bridge.py](../src/my_ai_teacher/tutor_bridge.py), [server.py](../src/my_ai_teacher/server.py), [web_ui.py](../src/my_ai_teacher/web_ui.py), [cli.py](../src/my_ai_teacher/cli.py), [mcp_config.json](../plugin/antigravity/mcp_config.json)
- **Automated Tests:** [test_mcp_and_classroom.py](../tests/test_mcp_and_classroom.py)

---

## 1. Rationale

Splitting instruction (terminal text) from assessment (localhost web UI) creates severe cognitive friction and leaves new topics appearing empty in the browser. By persisting structured I-PS lessons (`lessons`) and concept-scoped tutor conversations (`chat_messages`) in SQLite, exposing a zero-dependency stdio MCP server (`my-ai-teacher mcp`), and bridging browser chat turns directly to the user's authenticated Antigravity CLI tutor (`agy -p --output-format stream-json --conversation <id>` for live SSE streaming, with `--output-format json` preserved for non-streaming callers), learners can study, read worked examples, chat with the tutor in real time, take refutational quizzes, and review FSRS flashcards in a single localhost classroom without breaking any pedagogical or runtime invariant.

## 2. Normative Requirements

- **REQ-006.1 (Structured Lesson Storage):** SQLite **MUST** persist one structured lesson per concept (`lessons` table) with `mental_map`, `worked_example_title`, `worked_example_code`, `worked_example_walkthrough`, `self_explain_prompt`, `practice_prompt`, and optional `contrastive_note`.
- **REQ-006.2 (Concept-Scoped Persistent Chat):** SQLite **MUST** persist browser tutor messages (`chat_messages` table) and store `tutor_conversation_id` per concept (`concepts.tutor_conversation_id`) to keep tutor context bounded to 1–2 concepts and prevent long-session degradation.
- **REQ-006.3 (Track A Isolation Preserved):** Browser chat turns (`POST /api/chat` and `POST /api/chat/stream`) and lesson views **MUST NOT** mutate Track A FSRS-5 `cards` stability/difficulty curves.
- **REQ-006.4 (Zero-Dependency Stdio MCP Server):** `my-ai-teacher mcp` **MUST** implement JSON-RPC 2.0 MCP (`initialize`, `tools/list`, `tools/call`, `ping`) using Python 3.12 stdlib only, expose both classroom/assessment and Phase 0/Track A tools, verify server health/readiness on `my_ai_teacher_open`, align its reported version with `my-ai-teacher.__version__`, and **MUST** be registered in `plugin/antigravity/mcp_config.json`.
- **REQ-006.5 (Localhost Classroom + Antigravity Bridge):** `server.py` **MUST** remain strictly bound to `127.0.0.1`/`localhost`, harden `POST` endpoints against cross-origin localhost CSRF, expose `GET /api/concept`, `POST /api/lesson`, `POST /api/lesson/generate` (honoring `lang` and topic `mode` option count, and surfacing quiz validation warnings), `POST /api/chat`, and `POST /api/chat/stream` (`text/event-stream` SSE streaming `start`, `delta`, `done`, and `error` events backed by `agy --output-format stream-json`), and support an injectable tutor bridge for deterministic offline tests.
- **REQ-006.6 (XSS-Safe Interactive Classroom UI, Full EN/PT-BR i18n & Streaming Markdown Chat):** `web_ui.py` **MUST** render clickable topic/concept navigation, structured lesson view (with automatic fade-out of the self-explanation card when `auto_explain_faded == true`), embedded live Antigravity tutor chat streamed progressively via SSE (`POST /api/chat/stream`, with confidence pills, `/example` escape hatch, rich Markdown formatting — headings, bold/italic/strikethrough, inline code, lists, blockquotes, tables, safe `http(s)` links, horizontal rules — and syntax-highlighted fenced code blocks with language/theme selector and copy button), concept-scoped and global Track B quizzes (refreshing sidebar/retest alerts immediately after submission), Track A FSRS reviews, and complete EN/PT-BR UI switching using safe DOM APIs (`createElement` + `textContent` — never raw `innerHTML` with user or model text).

## 3. Non-Goals / Forbidden Patterns

- **MUST NOT** add external runtime packages (`mcp`, `fastapi`, `uvicorn`, etc.).
- **MUST NOT** bind the HTTP server to `0.0.0.0` or require external cloud API keys when `agy` CLI is authenticated locally.
- **MUST NOT** spawn per-turn verifier subagents inside the live browser chat loop (`YASIR-2026`).

## 4. Acceptance Criteria

- [x] `TutorDB` persists and migrates `lessons`, `chat_messages`, and `concepts.tutor_conversation_id` cleanly (`test_lesson_and_chat_persistence_and_migration`).
- [x] `my-ai-teacher mcp` handles `initialize`, `tools/list`, and `tools/call` for status, lessons, quizzes, attempts, and chat replies over stdio JSON-RPC (`test_mcp_server_jsonrpc_lifecycle_and_tools`).
- [x] `POST /api/chat` and `POST /api/chat/stream` (SSE) persist messages, preserve `conversation_id` across turns, stream deltas progressively, and never mutate Track A FSRS `cards` (`test_classroom_endpoints_and_chat_bridge_preserve_track_a`, `test_chat_stream_sse_emits_deltas_persists_and_preserves_track_a`).
- [x] `GET /` renders the Web Classroom UI without leaking quiz answer keys (`test_web_classroom_html_and_concept_endpoint`).
