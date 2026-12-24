"""Tests for SPEC-006: Web Classroom, Structured Lessons, MCP Server & Tutor Bridge."""

from __future__ import annotations

import io
import json
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from my_ai_teacher import __version__
from my_ai_teacher.db import TutorDB
from my_ai_teacher.mcp_server import handle_rpc_request, serve_stdio
from my_ai_teacher.server import create_server
from my_ai_teacher.tutor_bridge import AntigravityTutorBridge
from my_ai_teacher.web_ui import HTML_APP


def _req(url: str, method: str = "GET", body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = Request(url, data=data, headers=headers, method=method)
    with urlopen(req, timeout=5) as resp:
        return resp.status, resp.read().decode("utf-8")


class TestClassroomAndMCP(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "tutor.db"
        self.db = TutorDB(self.db_path)
        self.db.init_topic("nextjs-adv", "Next.js Avançado", mode="technical")
        self.db.add_fact("nextjs-adv", "Next.js Docs", "RSC executes on server.")
        self.db.add_fact("nextjs-adv", "React Docs", "use client creates a module boundary.")
        self.db.add_concept("nextjs-adv", "rsc-boundaries", "RSC e Fronteira use client")
        self.db.promote_concept("nextjs-adv", "rsc-boundaries", "mapped")

    def tearDown(self) -> None:
        self.db.close()
        self.tmp.cleanup()

    def test_lesson_and_chat_persistence_and_migration(self) -> None:
        # Simulate an older v1 SQLite database without tutor_conversation_id or lessons table
        legacy_path = Path(self.tmp.name) / "legacy.db"
        with sqlite3.connect(legacy_path) as conn:
            conn.executescript(
                """
                CREATE TABLE topics (id INTEGER PRIMARY KEY, slug TEXT UNIQUE, title TEXT, mode TEXT, created_at TEXT);
                CREATE TABLE concepts (
                    id INTEGER PRIMARY KEY, topic_id INTEGER, slug TEXT, title TEXT,
                    stage TEXT DEFAULT 'unseen', needs_review INTEGER DEFAULT 0,
                    confusable_group TEXT DEFAULT '', auto_explain_streak INTEGER DEFAULT 0,
                    retest_due_at TEXT, updated_at TEXT
                );
                """
            )
        migrated = TutorDB(legacy_path)
        cols = {
            r["name"] for r in migrated.conn.execute("PRAGMA table_info(concepts)").fetchall()
        }
        self.assertIn("tutor_conversation_id", cols)
        migrated.close()

        lesson = self.db.save_lesson(
            topic_slug="nextjs-adv",
            concept_slug="rsc-boundaries",
            mental_map="Mapa mental de teste.",
            worked_example_title="Padrão Donut",
            worked_example_code="export default function Page() { return null; }",
            worked_example_walkthrough="Passo 1: roda no servidor.",
            self_explain_prompt="Por que children funciona?",
            practice_prompt="Implemente um modal cliente com conteúdo servidor.",
        )
        self.assertEqual(lesson["worked_example_title"], "Padrão Donut")

        msg = self.db.add_chat_message(
            "nextjs-adv", "rsc-boundaries", "user", "Porque o import fica no pai", confidence="sure"
        )
        self.assertEqual(msg["confidence"], "sure")
        detail = self.db.concept_detail("nextjs-adv", "rsc-boundaries")
        self.assertEqual(detail["lesson"]["mental_map"], "Mapa mental de teste.")
        self.assertEqual(len(detail["chat_messages"]), 1)

    def test_mcp_server_jsonrpc_lifecycle_and_tools(self) -> None:
        init_resp = handle_rpc_request(self.db, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertIsNotNone(init_resp)
        assert init_resp is not None
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "my-ai-teacher")
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], __version__)

        # Notifications produce no reply
        notif_resp = handle_rpc_request(
            self.db, {"jsonrpc": "2.0", "method": "notifications/initialized"}
        )
        self.assertIsNone(notif_resp)

        list_resp = handle_rpc_request(self.db, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert list_resp is not None
        tool_names = {t["name"] for t in list_resp["result"]["tools"]}
        for expected in (
            "my_ai_teacher_open",
            "my_ai_teacher_save_lesson",
            "my_ai_teacher_reply_chat",
            "my_ai_teacher_init_topic",
            "my_ai_teacher_add_fact",
            "my_ai_teacher_add_concept",
            "my_ai_teacher_due_cards",
            "my_ai_teacher_review_card",
        ):
            self.assertIn(expected, tool_names)

        # Exercise Phase 0 + Track A MCP tools end-to-end
        r_topic = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {"name": "my_ai_teacher_init_topic", "arguments": {"slug": "mcp-t", "title": "MCP Topic"}},
            },
        )
        assert r_topic is not None and not r_topic["result"]["isError"]
        for src in ("Source A", "Source B"):
            r_fact = handle_rpc_request(
                self.db,
                {
                    "jsonrpc": "2.0",
                    "id": 11,
                    "method": "tools/call",
                    "params": {
                        "name": "my_ai_teacher_add_fact",
                        "arguments": {"topic_slug": "mcp-t", "source": src, "claim": "Claim"},
                    },
                },
            )
            assert r_fact is not None and not r_fact["result"]["isError"]
        r_con = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {
                    "name": "my_ai_teacher_add_concept",
                    "arguments": {"topic_slug": "mcp-t", "slug": "c1", "title": "C1", "counterintuitive": True},
                },
            },
        )
        assert r_con is not None and not r_con["result"]["isError"]
        r_card = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {
                    "name": "my_ai_teacher_add_card",
                    "arguments": {"topic_slug": "mcp-t", "concept_slug": "c1", "front": "Q", "back": "A"},
                },
            },
        )
        assert r_card is not None and not r_card["result"]["isError"]
        card_id = json.loads(r_card["result"]["content"][0]["text"])["card_id"]
        r_due = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 14,
                "method": "tools/call",
                "params": {"name": "my_ai_teacher_due_cards", "arguments": {"topic_slug": "mcp-t"}},
            },
        )
        assert r_due is not None and len(json.loads(r_due["result"]["content"][0]["text"])["cards"]) == 1
        r_rev = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 15,
                "method": "tools/call",
                "params": {"name": "my_ai_teacher_review_card", "arguments": {"card_id": card_id, "rating": 3}},
            },
        )
        assert r_rev is not None and json.loads(r_rev["result"]["content"][0]["text"])["card"]["reps"] == 1

        # Call my_ai_teacher_save_lesson and my_ai_teacher_open over stdio stream
        stdin = io.StringIO(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "my_ai_teacher_save_lesson",
                        "arguments": {
                            "topic_slug": "nextjs-adv",
                            "concept_slug": "rsc-boundaries",
                            "mental_map": "Mapa salvo via MCP.",
                            "worked_example_title": "Exemplo MCP",
                            "self_explain_prompt": "Por que funciona?",
                        },
                    },
                }
            )
            + "\n"
            + json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "my_ai_teacher_open",
                        "arguments": {
                            "port": 8765,
                            "topic_slug": "nextjs-adv",
                            "concept_slug": "rsc-boundaries",
                        },
                    },
                }
            )
            + "\n"
        )
        stdout = io.StringIO()
        fake_starter = lambda db_path, port: {"url": f"http://127.0.0.1:{port}", "port": port, "started": False}
        rc = serve_stdio(self.db, stdin=stdin, stdout=stdout, server_starter=fake_starter)
        self.assertEqual(rc, 0)
        lines = [json.loads(l) for l in stdout.getvalue().strip().splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertFalse(lines[0]["result"]["isError"])
        open_payload = json.loads(lines[1]["result"]["content"][0]["text"])
        self.assertEqual(
            open_payload["url"],
            "http://127.0.0.1:8765#topic=nextjs-adv&concept=rsc-boundaries",
        )
        self.assertIsNotNone(self.db.get_lesson("nextjs-adv", "rsc-boundaries"))

    def test_classroom_endpoints_and_chat_bridge_preserve_track_a(self) -> None:
        # Seed a Track A FSRS card to assert chat never mutates Track A
        card_id = self.db.add_card("nextjs-adv", "rsc-boundaries", "O que 'use client' cria?", "Fronteira de módulo")
        card_before = self.db.get_card(card_id)

        invoked_cmds: list[list[str]] = []

        def fake_runner(cmd: list[str], env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
            invoked_cmds.append(cmd)
            if "--conversation" in cmd:
                reply_text = "Boa! Agora teste um caso de borda."
                conv_id = cmd[cmd.index("--conversation") + 1]
            else:
                reply_text = "Ótima resposta inicial! Qual é o papel do grafo de imports?"
                conv_id = "conv-test-123"
            out = json.dumps({"conversation_id": conv_id, "status": "SUCCESS", "response": reply_text})
            return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", runner=fake_runner)
        server = create_server(self.db, host="127.0.0.1", port=0, tutor_bridge=bridge)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"
            status, html = _req(f"{base}/")
            self.assertEqual(status, 200)
            self.assertIn("Tutor Antigravity", html)

            # Save lesson via API
            status, body = _req(
                f"{base}/api/lesson",
                method="POST",
                body={
                    "topic_slug": "nextjs-adv",
                    "concept_slug": "rsc-boundaries",
                    "mental_map": "RSC roda no servidor.",
                    "worked_example_title": "Donut",
                    "worked_example_code": "<Client><Server /></Client>",
                    "worked_example_walkthrough": "1. Server roda antes.",
                    "self_explain_prompt": "Por que funciona?",
                },
            )
            self.assertEqual(status, 200)

            # First chat turn creates conversation_id
            status, body = _req(
                f"{base}/api/chat",
                method="POST",
                body={
                    "topic_slug": "nextjs-adv",
                    "concept_slug": "rsc-boundaries",
                    "message": "Porque o Server Component é importado na Page.",
                    "confidence": "sure",
                },
            )
            self.assertEqual(status, 200)
            turn1 = json.loads(body)
            self.assertEqual(turn1["conversation_id"], "conv-test-123")
            self.assertNotIn("--conversation", invoked_cmds[0])

            # Second chat turn reuses conversation_id
            status, body = _req(
                f"{base}/api/chat",
                method="POST",
                body={
                    "topic_slug": "nextjs-adv",
                    "concept_slug": "rsc-boundaries",
                    "message": "Se importar no cliente, entra no bundle.",
                },
            )
            self.assertEqual(status, 200)
            self.assertIn("--conversation", invoked_cmds[1])
            self.assertIn("conv-test-123", invoked_cmds[1])

            # Concept detail reflects 4 chat messages (2 user + 2 tutor)
            status, body = _req(f"{base}/api/concept?topic=nextjs-adv&concept=rsc-boundaries")
            self.assertEqual(status, 200)
            detail = json.loads(body)
            self.assertEqual(len(detail["chat_messages"]), 4)
            self.assertEqual(detail["concept"]["tutor_conversation_id"], "conv-test-123")

            # Track A FSRS card must be untouched by browser chat turns
            card_after = self.db.get_card(card_id)
            self.assertEqual(card_before["stability"], card_after["stability"])
            self.assertEqual(card_before["reps"], card_after["reps"])
        finally:
            server.shutdown()
            server.server_close()

    def test_chat_timeout_returns_clean_json_502(self) -> None:
        def timeout_runner(cmd: list[str], env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
            raise subprocess.TimeoutExpired(cmd=cmd, timeout=timeout)

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", timeout_seconds=5, runner=timeout_runner)
        server = create_server(self.db, host="127.0.0.1", port=0, tutor_bridge=bridge)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with self.assertRaises(HTTPError) as ctx:
                _req(
                    f"http://127.0.0.1:{port}/api/chat",
                    method="POST",
                    body={
                        "topic_slug": "nextjs-adv",
                        "concept_slug": "rsc-boundaries",
                        "message": "o que é RSC?",
                    },
                )
            self.assertEqual(ctx.exception.code, 502)
            payload = json.loads(ctx.exception.read().decode("utf-8"))
            self.assertIn("timed out", payload["error"])
        finally:
            server.shutdown()
            server.server_close()

    def test_chat_markdown_and_code_blocks_renderer_is_xss_safe(self) -> None:
        self.assertIn("function renderMarkdownBlocks(", HTML_APP)
        self.assertIn("function appendInlineMarkdown(", HTML_APP)
        self.assertIn(".md-table-wrap", HTML_APP)

        node_bin = shutil.which("node")
        if not node_bin:
            return

        match = re.search(r"<script>(.*)</script>", HTML_APP, re.DOTALL)
        self.assertIsNotNone(match)
        assert match is not None
        script_src = match.group(1)

        # Extract definitions from `function el(` through `function renderFormattedText(...) { ... }`
        start = script_src.index("function el(")
        end = script_src.index("function showMainView(")
        renderer_src = script_src[start:end]

        js_harness = f"""
const vm = require('vm');

class FakeNode {{
  constructor(tag, text = '') {{
    this.tag = tag;
    this.text = text;
    this.className = '';
    this.children = [];
    this.dataset = {{}};
    this.style = {{}};
    this._classes = new Set();
    this.classList = {{
      add: (...cs) => cs.forEach(c => this._classes.add(c)),
      contains: (c) => this._classes.has(c),
    }};
  }}
  set textContent(v) {{
    this.children = [];
    this.text = String(v);
  }}
  get textContent() {{
    return this.children.length ? this.children.map(c => c.textContent).join('') : this.text;
  }}
  set innerHTML(v) {{
    if (v !== '') throw new Error('XSS violation: non-empty innerHTML write attempted: ' + v);
    this.children = [];
    this.text = '';
  }}
  appendChild(child) {{
    if (child.tag === '#fragment') {{
      this.children.push(...child.children);
    }} else {{
      this.children.push(child);
    }}
    return child;
  }}
  findAll(pred, out = []) {{
    if (pred(this)) out.push(this);
    for (const c of this.children) c.findAll(pred, out);
    return out;
  }}
}}

const sandbox = {{
  localStorage: {{ getItem: () => null, setItem: () => {{}} }},
  navigator: {{ clipboard: {{ writeText: async () => {{}} }} }},
  document: {{
    createElement: (tag) => new FakeNode(tag.toLowerCase()),
    createTextNode: (txt) => new FakeNode('#text', String(txt)),
    createDocumentFragment: () => new FakeNode('#fragment'),
    querySelectorAll: () => [],
  }},
  setTimeout: () => {{}},
}};

vm.runInNewContext({json.dumps(renderer_src)}, sandbox);

const sample = [
  '### Mapa mental de **RSC** (`"use client"`)',
  '',
  'Texto com *itálico*, **negrito com `codigo` dentro**, ~~riscado~~, snake_case_var e [Next Docs](https://nextjs.org/docs) + [XSS](javascript:alert(1)).',
  '',
  '> Dica importante com **destaque**',
  '',
  '- Item 1',
  '  - Subitem 1.1',
  '- [x] Tarefa feita',
  '',
  '1. Primeiro passo',
  '2. Segundo passo',
  '',
  '| Camada | Onde roda |',
  '| --- | :---: |',
  '| Server Component | **Servidor** |',
  '| Client Component | `Browser` |',
  '',
  '```tsx',
  '"use client";',
  'export function Btn({{ id }}: {{ id: number }}) {{',
  '  return <button>{{`Comprar #${{id}}`}}</button>;',
  '}}',
  '```',
  '',
  '---',
  '',
  '~~~python',
  'def soma(a, b):',
  '    return a + b',
  '~~~',
  '',
  '<script>alert(1)</script><img src=x onerror=alert(2)>',
].join('\\n');

const root = sandbox.document.createElement('div');
sandbox.renderFormattedText(root, sample);

const assert = (cond, msg) => {{ if (!cond) throw new Error('ASSERT FAILED: ' + msg); }};
assert(root.classList.contains('md-body'), 'root must have md-body');
assert(root.findAll(n => n.tag === 'h3').length === 1, 'should render h3 heading');
assert(root.findAll(n => n.tag === 'strong').length >= 4, 'should render bold segments');
assert(root.findAll(n => n.tag === 'em').length === 1, 'only *itálico* should be italic (not snake_case_var)');
assert(root.findAll(n => n.tag === 'del').length === 1, 'should render strikethrough');
assert(root.findAll(n => n.tag === 'code' && n.className === 'md-code').length >= 3, 'should render inline code');
assert(root.findAll(n => n.tag === 'blockquote').length === 1, 'should render blockquote');
assert(root.findAll(n => n.tag === 'ul').length === 2, 'should render nested ul');
assert(root.findAll(n => n.tag === 'ol').length === 1, 'should render ol');
assert(root.findAll(n => n.className === 'md-task-item').length === 1, 'should render task list item');
assert(root.findAll(n => n.tag === 'table').length === 1, 'should render GFM table');
assert(root.findAll(n => n.tag === 'hr').length === 1, 'should render horizontal rule');

const links = root.findAll(n => n.tag === 'a');
assert(links.length === 1 && links[0].href === 'https://nextjs.org/docs', 'only safe https link allowed');

const codeBlocks = root.findAll(n => n.className === 'code-wrap');
assert(codeBlocks.length === 2, 'should render both ```tsx and ~~~python fenced code blocks');
assert(codeBlocks[0].textContent.includes('`Comprar #${{id}}`'), 'template literal backticks preserved inside fence');
assert(codeBlocks[1].textContent.includes('def soma(a, b):'), 'tilde python fence preserved');

// Verify raw HTML tags are never created as DOM elements (XSS-safe)
assert(root.findAll(n => n.tag === 'script' || n.tag === 'img').length === 0, 'XSS tags must remain plain text');
assert(root.textContent.includes('<script>alert(1)</script>'), 'raw HTML text preserved literally');

console.log('MARKDOWN_TEST_OK');
"""
        proc = subprocess.run(
            [node_bin, "-e", js_harness],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Node Markdown test failed:\n{proc.stderr}\n{proc.stdout}")
        self.assertIn("MARKDOWN_TEST_OK", proc.stdout)

    def test_generate_lesson_respects_exam_enem_lang_and_surfaces_warnings(self) -> None:
        self.db.init_topic("enem-bio", "ENEM Biologia", mode="exam_enem")
        self.db.add_fact("enem-bio", "INEP Matriz", "Ecologia")
        self.db.add_fact("enem-bio", "Amabis", "Ciclos biogeoquímicos")
        self.db.add_concept("enem-bio", "carbono", "Ciclo do Carbono")

        captured_prompts: list[str] = []

        def fake_runner(cmd: list[str], env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
            prompt_text = cmd[cmd.index("-p") + 1]
            captured_prompts.append(prompt_text)
            payload = {
                "mental_map": "Carbon cycles between atmosphere and biosphere.",
                "worked_example_title": "Photosynthesis vs Respiration",
                "worked_example_code": "CO2 + H2O -> Glucose + O2",
                "worked_example_walkthrough": "1. Carbon fixation.",
                "self_explain_prompt": "Why does deforestation raise atmospheric CO2?",
                "practice_prompt": "Predict the effect of ocean warming.",
                "contrastive_note": "",
                "quiz_items": [
                    {
                        "question": "Valid 5-option ENEM item",
                        "options": ["A", "B", "C", "D", "E"],
                        "correct_index": 0,
                        "refutations": {"1": "r1", "2": "r2", "3": "r3", "4": "r4"},
                        "explanation": "Exp",
                    },
                    {
                        "question": "Invalid 3-option item in exam_enem mode",
                        "options": ["A", "B", "C"],
                        "correct_index": 0,
                        "refutations": {"1": "r1", "2": "r2"},
                        "explanation": "Exp",
                    },
                ],
            }
            out = json.dumps({"conversation_id": "gen-1", "response": json.dumps(payload)})
            return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", runner=fake_runner)
        res = bridge.generate_lesson(self.db, "enem-bio", "carbono", lang="en")
        self.assertIn("EXACTLY 5 options", captured_prompts[0])
        self.assertIn("strictly in English", captured_prompts[0])
        self.assertEqual(res["quiz_items_added"], 1)
        self.assertEqual(len(res["quiz_warnings"]), 1)

    def test_chat_prompt_enforces_fade_out_and_ps_i_turn_cap(self) -> None:
        self.db.add_concept(
            "nextjs-adv",
            "hydration-mismatch",
            "Hydration Mismatch",
            prereqs=["rsc-boundaries"],
            counterintuitive=True,
        )
        # Unlock prereq to transfer_1 so PS-I is eligible
        self.db.log_attempt("nextjs-adv", "rsc-boundaries", "transfer", "T1", "ok", True, "sure")
        self.db.promote_concept("nextjs-adv", "rsc-boundaries", "transfer_1")
        # Also trigger auto_explain_faded on hydration-mismatch
        self.db.log_attempt("nextjs-adv", "hydration-mismatch", "self_explain", "P1", "A1", True, "sure")
        self.db.log_attempt("nextjs-adv", "hydration-mismatch", "self_explain", "P2", "A2", True, "sure")

        prompts: list[str] = []

        def fake_runner(cmd: list[str], env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
            prompts.append(cmd[cmd.index("-p") + 1])
            out = json.dumps({"conversation_id": "psi-conv-1", "response": "Ok"})
            return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", runner=fake_runner)
        bridge.send_chat(self.db, "nextjs-adv", "hydration-mismatch", "My guess 1", lang="en")
        self.assertIn("AUTO-EXPLAIN FADE-OUT ATIVO", prompts[0])
        self.assertIn("PRODUCTIVE FAILURE SELETIVO (PS-I) ATIVO (turno 1/2)", prompts[0])

        bridge.send_chat(self.db, "nextjs-adv", "hydration-mismatch", "My guess 2", lang="en")
        self.assertIn("PS-I turn 2/2 reached", prompts[1])
        self.assertFalse(self.db.get_concept("nextjs-adv", "hydration-mismatch")["ps_i_eligible"])

    def test_web_ui_includes_fade_out_and_full_i18n_hooks(self) -> None:
        self.assertIn("lesson-self-explain-faded", HTML_APP)
        self.assertIn("auto_explain_faded", HTML_APP)
        self.assertIn("lpTitle: 'Layout & Widths'", HTML_APP)
        self.assertIn("retest_cleared", HTML_APP)
        self.assertIn("lang: appLang", HTML_APP)
        self.assertIn("/api/chat/stream", HTML_APP)
        self.assertIn("function parseSseFrames(", HTML_APP)
        self.assertIn("chatStreaming: 'Streaming...'", HTML_APP)

    def test_chat_stream_sse_emits_deltas_persists_and_preserves_track_a(self) -> None:
        card_id = self.db.add_card(
            "nextjs-adv", "rsc-boundaries", "O que 'use client' cria?", "Fronteira de módulo"
        )
        card_before = self.db.get_card(card_id)
        invoked_cmds: list[list[str]] = []

        def fake_stream_runner(cmd: list[str], env: dict[str, str], timeout: int):
            invoked_cmds.append(cmd)
            if "--conversation" in cmd:
                conv_id = cmd[cmd.index("--conversation") + 1]
                events = [
                    {"event": "init", "conversation_id": conv_id},
                    {
                        "event": "step_update",
                        "step_update": {
                            "conversation_id": conv_id,
                            "step_index": 1,
                            "state": "ACTIVE",
                            "step_type": "agent_response",
                            "text_delta": "Exato! ",
                        },
                    },
                    {
                        "event": "step_update",
                        "step_update": {
                            "conversation_id": conv_id,
                            "step_index": 1,
                            "state": "DONE",
                            "step_type": "agent_response",
                            "text_delta": "Agora teste o caso de borda.",
                        },
                    },
                    {
                        "event": "result",
                        "result": {
                            "conversation_id": conv_id,
                            "status": "SUCCESS",
                            "response": "Exato! Agora teste o caso de borda.",
                        },
                    },
                ]
            else:
                conv_id = "conv-sse-123"
                events = [
                    {"event": "init", "conversation_id": conv_id},
                    {
                        "event": "step_update",
                        "step_update": {
                            "conversation_id": conv_id,
                            "step_index": 0,
                            "state": "DONE",
                            "step_type": "user_input",
                        },
                    },
                    {
                        "event": "step_update",
                        "step_update": {
                            "conversation_id": conv_id,
                            "step_index": 1,
                            "state": "ACTIVE",
                            "step_type": "agent_response",
                            "text_delta": "Boa ",
                        },
                    },
                    {
                        "event": "step_update",
                        "step_update": {
                            "conversation_id": conv_id,
                            "step_index": 1,
                            "state": "DONE",
                            "step_type": "agent_response",
                            "text_delta": "resposta!",
                        },
                    },
                    {
                        "event": "result",
                        "result": {
                            "conversation_id": conv_id,
                            "status": "SUCCESS",
                            "response": "Boa resposta!",
                        },
                    },
                ]
            for ev in events:
                yield json.dumps(ev) + "\n"

        def parse_sse(raw: str) -> list[tuple[str, dict]]:
            frames = []
            for block in raw.strip().split("\n\n"):
                ev_name = "message"
                data_lines = []
                for line in block.splitlines():
                    if line.startswith("event:"):
                        ev_name = line.split(":", 1)[1].strip()
                    elif line.startswith("data:"):
                        data_lines.append(line.split(":", 1)[1].strip())
                if data_lines:
                    frames.append((ev_name, json.loads("\n".join(data_lines))))
            return frames

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", stream_runner=fake_stream_runner)
        server = create_server(self.db, host="127.0.0.1", port=0, tutor_bridge=bridge)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"
            req1 = Request(
                f"{base}/api/chat/stream",
                data=json.dumps(
                    {
                        "topic_slug": "nextjs-adv",
                        "concept_slug": "rsc-boundaries",
                        "message": "Server Component roda no servidor.",
                        "confidence": "sure",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
                method="POST",
            )
            with urlopen(req1, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertTrue(resp.headers.get("Content-Type", "").startswith("text/event-stream"))
                raw1 = resp.read().decode("utf-8")

            events1 = parse_sse(raw1)
            names1 = [e[0] for e in events1]
            self.assertEqual(names1, ["start", "delta", "delta", "done"])
            self.assertEqual("".join(p["text"] for n, p in events1 if n == "delta"), "Boa resposta!")
            self.assertEqual(events1[-1][1]["conversation_id"], "conv-sse-123")
            self.assertEqual(events1[-1][1]["tutor_message"]["content"], "Boa resposta!")
            self.assertIn("stream-json", invoked_cmds[0])
            self.assertNotIn("--conversation", invoked_cmds[0])

            # Second turn reuses conversation_id
            req2 = Request(
                f"{base}/api/chat/stream",
                data=json.dumps(
                    {
                        "topic_slug": "nextjs-adv",
                        "concept_slug": "rsc-boundaries",
                        "message": "E o client component hidrata no browser.",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(req2, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                raw2 = resp.read().decode("utf-8")

            events2 = parse_sse(raw2)
            self.assertEqual([e[0] for e in events2], ["start", "delta", "delta", "done"])
            self.assertIn("--conversation", invoked_cmds[1])
            self.assertIn("conv-sse-123", invoked_cmds[1])

            detail = self.db.concept_detail("nextjs-adv", "rsc-boundaries")
            self.assertEqual(len(detail["chat_messages"]), 4)
            self.assertEqual(detail["concept"]["tutor_conversation_id"], "conv-sse-123")

            # Track A FSRS card must be untouched by SSE chat turns
            card_after = self.db.get_card(card_id)
            self.assertEqual(card_before["stability"], card_after["stability"])
            self.assertEqual(card_before["reps"], card_after["reps"])
        finally:
            server.shutdown()
            server.server_close()

    def test_chat_stream_sse_handles_validation_and_mid_stream_errors(self) -> None:
        def error_stream_runner(cmd: list[str], env: dict[str, str], timeout: int):
            yield json.dumps(
                {
                    "event": "result",
                    "result": {"status": "ERROR", "error": "upstream model failure"},
                }
            ) + "\n"

        bridge = AntigravityTutorBridge(agy_bin="/fake/agy", stream_runner=error_stream_runner)
        server = create_server(self.db, host="127.0.0.1", port=0, tutor_bridge=bridge)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"
            # Empty message returns 400 JSON before SSE starts
            with self.assertRaises(HTTPError) as ctx:
                _req(
                    f"{base}/api/chat/stream",
                    method="POST",
                    body={
                        "topic_slug": "nextjs-adv",
                        "concept_slug": "rsc-boundaries",
                        "message": "   ",
                    },
                )
            self.assertEqual(ctx.exception.code, 400)

            # Mid-stream error surfaces as SSE error event
            status, raw = _req(
                f"{base}/api/chat/stream",
                method="POST",
                body={
                    "topic_slug": "nextjs-adv",
                    "concept_slug": "rsc-boundaries",
                    "message": "Oi tutor",
                },
            )
            self.assertEqual(status, 200)
            self.assertIn("event: start", raw)
            self.assertIn("event: error", raw)
            self.assertIn("upstream model failure", raw)
        finally:
            server.shutdown()
            server.server_close()

    def test_js_sse_frame_parser_handles_chunk_boundaries(self) -> None:
        node_bin = shutil.which("node")
        if not node_bin:
            return
        match = re.search(r"<script>(.*)</script>", HTML_APP, re.DOTALL)
        self.assertIsNotNone(match)
        assert match is not None
        script_src = match.group(1)
        start = script_src.index("function parseSseFrames(")
        end = script_src.index("async function sendChatMessage(")
        parser_src = script_src[start:end]

        js_harness = f"""
const vm = require('vm');
const sandbox = {{}};
vm.runInNewContext({json.dumps(parser_src)}, sandbox);
const assert = (c, m) => {{ if (!c) throw new Error(m); }};

const c1 = 'event: delta\\r\\ndata: {{"text":"Oi "}}\\r\\n\\r\\nevent: del';
const r1 = sandbox.parseSseFrames(c1);
assert(r1.frames.length === 1, 'expected 1 complete frame');
assert(r1.frames[0].event === 'delta', 'expected delta event');
assert(JSON.parse(r1.frames[0].data).text === 'Oi ', 'expected Oi ');

const c2 = r1.rest + 'ta\\ndata: {{"text":"mundo"}}\\n\\nevent: done\\ndata: {{"ok":true}}\\n\\n';
const r2 = sandbox.parseSseFrames(c2);
assert(r2.frames.length === 2, 'expected 2 frames in second chunk');
assert(r2.frames[0].event === 'delta' && JSON.parse(r2.frames[0].data).text === 'mundo', 'expected mundo');
assert(r2.frames[1].event === 'done' && JSON.parse(r2.frames[1].data).ok === true, 'expected done');
assert(r2.rest === '', 'expected empty rest');
console.log('SSE_PARSER_OK');
"""
        proc = subprocess.run(
            [node_bin, "-e", js_harness],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Node SSE parser test failed:\n{proc.stderr}\n{proc.stdout}")
        self.assertIn("SSE_PARSER_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
