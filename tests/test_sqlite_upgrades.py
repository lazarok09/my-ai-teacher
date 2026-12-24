import io
import json
import sqlite3
import tempfile
import threading
import time
import unittest
import urllib.request
from contextlib import redirect_stdout
from pathlib import Path

from my_ai_teacher.cli import main as cli_main
from my_ai_teacher.db import TutorDB
from my_ai_teacher.mcp_server import handle_rpc_request
from my_ai_teacher.server import create_server


class TestSQLiteUpgrades(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "tutor.db"
        self.db = TutorDB(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.tmpdir.cleanup()

    def _seed_grounded_topic(self, slug: str = "algo", title: str = "Algorithms") -> None:
        self.db.init_topic(slug, title, mode="technical")
        self.db.add_fact(
            slug,
            "CLRS",
            "Funções recursivas usam pilha de execução para resolver subproblemas",
            "ch.4",
        )
        self.db.add_fact(
            slug,
            "Sedgewick",
            "Árvores balanceadas garantem busca logarítmica",
            "ch.3",
        )

    def test_busy_timeout_and_concurrent_writes(self) -> None:
        timeout_ms = self.db.conn.execute("PRAGMA busy_timeout").fetchone()[0]
        journal_mode = str(self.db.conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
        synchronous = self.db.conn.execute("PRAGMA synchronous").fetchone()[0]
        fk = self.db.conn.execute("PRAGMA foreign_keys").fetchone()[0]

        self.assertEqual(timeout_ms, 5000)
        self.assertEqual(journal_mode, "wal")
        self.assertEqual(synchronous, 1)  # NORMAL
        self.assertEqual(fk, 1)

        self._seed_grounded_topic("conc", "Concurrency")

        # Hold an active write lock on a separate connection briefly while another
        # TutorDB instance performs a write; busy_timeout must wait instead of failing.
        holder = sqlite3.connect(str(self.db_path), isolation_level=None)
        writer_errors: list[Exception] = []
        writer_done = threading.Event()

        def concurrent_writer() -> None:
            other = TutorDB(self.db_path)
            try:
                other.add_fact("conc", "Concurrent Source", "Written safely under busy_timeout")
            except Exception as exc:  # pragma: no cover - assertion target
                writer_errors.append(exc)
            finally:
                other.close()
                writer_done.set()

        try:
            holder.execute("BEGIN IMMEDIATE")
            holder.execute(
                "INSERT INTO facts (topic_id, source, claim, url_or_ref, created_at) "
                "VALUES (1, 'Lock Holder', 'Brief lock', '', '2026-01-01T00:00:00+00:00')"
            )
            t = threading.Thread(target=concurrent_writer)
            t.start()
            time.sleep(0.15)
            holder.execute("COMMIT")
            t.join(timeout=5.0)
        finally:
            holder.close()

        self.assertTrue(writer_done.is_set())
        self.assertEqual(writer_errors, [])
        sources = {f["source"] for f in self.db.list_facts("conc")}
        self.assertIn("Concurrent Source", sources)

    def test_explicit_secondary_indexes_exist_and_are_used(self) -> None:
        existing_indexes = {
            row[0]
            for row in self.db.conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'index'"
            ).fetchall()
        }
        expected = {
            "idx_cards_due_at",
            "idx_cards_concept_due",
            "idx_attempts_concept_track",
            "idx_chat_messages_concept_id",
            "idx_concept_prereqs_prereq_id",
            "idx_facts_topic_id",
            "idx_quiz_items_concept_id",
            "idx_concepts_retest",
        }
        self.assertTrue(expected.issubset(existing_indexes), f"Missing: {expected - existing_indexes}")

        def plan_text(sql: str, params: tuple = ()) -> str:
            rows = self.db.conn.execute(f"EXPLAIN QUERY PLAN {sql}", params).fetchall()
            return " | ".join(str(r["detail"]) for r in rows)

        self.assertIn("idx_cards_due_at", plan_text("SELECT * FROM cards WHERE due_at <= ?", ("2026-01-01",)))
        self.assertIn(
            "idx_attempts_concept_track",
            plan_text("SELECT * FROM attempts WHERE concept_id = ? AND track = ?", (1, "transfer")),
        )
        self.assertIn(
            "idx_chat_messages_concept_id",
            plan_text("SELECT * FROM chat_messages WHERE concept_id = ? ORDER BY id ASC", (1,)),
        )
        self.assertIn(
            "idx_concept_prereqs_prereq_id",
            plan_text("SELECT concept_id FROM concept_prereqs WHERE prereq_id = ?", (1,)),
        )

    def test_recursive_cte_prereq_chain_blocked_dependents_and_next_unlocked(self) -> None:
        self._seed_grounded_topic("dag", "DAG Study")
        self.db.add_concept("dag", "a", "Concept A")
        self.db.add_concept("dag", "b", "Concept B", prereqs=["a"])
        self.db.add_concept("dag", "c", "Concept C", prereqs=["b"])
        self.db.add_concept("dag", "d", "Concept D", prereqs=["c"])
        self.db.add_concept("dag", "x", "Concept X")
        self.db.add_concept("dag", "y", "Concept Y", prereqs=["b", "x"])

        chain_d = self.db.prerequisite_chain("dag", "d")
        self.assertEqual([(n["slug"], n["depth"]) for n in chain_d], [("c", 1), ("b", 2), ("a", 3)])
        self.assertTrue(all(n["blocking"] for n in chain_d))

        deps_a = self.db.blocked_dependents("dag", "a")
        dep_map = {n["slug"]: n["depth"] for n in deps_a}
        self.assertEqual(dep_map, {"b": 1, "c": 2, "y": 2, "d": 3})

        # Initially only root concepts (a, x) are unlocked; a unlocks more dependents so comes first
        unlocked_0 = self.db.next_unlocked_concepts("dag")
        self.assertEqual([c["slug"] for c in unlocked_0], ["a", "x"])

        # Promote 'a' to transfer_1 -> 'b' unlocks, 'y' still blocked by 'x' and 'b'
        self.db.log_attempt("dag", "a", "transfer", "T1", "solid answer", True, "sure")
        self.db.promote_concept("dag", "a", "transfer_1")

        unlocked_1 = self.db.next_unlocked_concepts("dag")
        self.assertEqual({c["slug"] for c in unlocked_1}, {"b", "x"})

        chain_d_after = {n["slug"]: n for n in self.db.prerequisite_chain("dag", "d")}
        self.assertFalse(chain_d_after["a"]["blocking"])
        self.assertTrue(chain_d_after["b"]["blocking"])
        self.assertTrue(chain_d_after["c"]["blocking"])

        # concept_detail exposes prereq_chain and blocked_dependents
        detail_b = self.db.concept_detail("dag", "b")
        self.assertEqual([n["slug"] for n in detail_b["prereq_chain"]], ["a"])
        self.assertEqual({n["slug"] for n in detail_b["blocked_dependents"]}, {"c", "d", "y"})

    def test_recursive_cte_handles_cyclic_graph_safely(self) -> None:
        self._seed_grounded_topic("cyc", "Cyclic Graph")
        self.db.add_concept("cyc", "n1", "Node 1")
        self.db.add_concept("cyc", "n2", "Node 2", prereqs=["n1"])
        self.db.add_prereq("cyc", "n1", "n2")  # Introduce cycle n1 <-> n2

        chain = self.db.prerequisite_chain("cyc", "n1")
        deps = self.db.blocked_dependents("cyc", "n1")
        self.assertEqual([n["slug"] for n in chain], ["n2"])
        self.assertEqual([n["slug"] for n in deps], ["n2"])

    def test_fts5_search_across_entities_diacritics_upserts_and_track_a_isolation(self) -> None:
        self._seed_grounded_topic("algo", "Algorithms")
        self.db.add_concept("algo", "recursion", "Recursão e Pilha")
        card_id = self.db.add_card("algo", "recursion", "O que evita recursão infinita?", "Caso base.")
        card_before = self.db.get_card(card_id)

        self.db.save_lesson(
            topic_slug="algo",
            concept_slug="recursion",
            mental_map="Recursão divide um problema maior em subproblemas menores com caso base.",
            worked_example_title="Fatorial com caso base",
            worked_example_code="def fat(n): return 1 if n <= 1 else n * fat(n - 1)",
            worked_example_walkthrough="Cada chamada empilha um frame até atingir n <= 1.",
            self_explain_prompt="Por que sem caso base ocorre estouro de pilha?",
        )
        self.db.add_chat_message(
            "algo",
            "recursion",
            "user",
            "Confundi ponteiros C++ com recursão de cauda na revisão.",
            confidence="unsure",
        )
        self.db.log_attempt(
            "algo",
            "recursion",
            track="transfer",
            prompt="Explique o caso base",
            user_answer="Esqueci a condição de parada da recursão",
            passed=False,
            confidence="sure",
            failure_note="Omitiu condição de contorno: estouro de pilha garantido",
        )
        self.db.log_attempt(
            "algo",
            "recursion",
            track="transfer",
            prompt="Explique o caso base novamente",
            user_answer="A condição de parada evita estouro de pilha",
            passed=True,
            confidence="sure",
        )

        # Diacritic-insensitive PT-BR search ("funcoes" matches "Funções")
        hits_diacritic = self.db.search("funcoes")
        self.assertTrue(any(h["entity_type"] == "fact" for h in hits_diacritic))

        # Cross-entity search for "pilha" hits fact, lesson, and attempts
        hits_all = self.db.search("pilha", topic_slug="algo")
        hit_types = {h["entity_type"] for h in hits_all}
        self.assertTrue({"fact", "lesson", "attempt"}.issubset(hit_types))

        # failed_only=True returns ONLY failed attempts
        failed_hits = self.db.search("pilha", failed_only=True)
        self.assertEqual(len(failed_hits), 1)
        self.assertEqual(failed_hits[0]["entity_type"], "attempt")
        self.assertEqual(failed_hits[0]["passed"], 0)
        self.assertIn("Omitiu condição de contorno", failed_hits[0]["failure_note"])

        # Lesson UPSERT updates FTS index without leaving stale terms or duplicates
        self.db.save_lesson(
            topic_slug="algo",
            concept_slug="recursion",
            mental_map="Memoização evita recomputar subproblemas repetidos.",
            worked_example_title="Fibonacci memoizado",
            worked_example_code="cache = {}",
            worked_example_walkthrough="Armazena resultados já calculados.",
            self_explain_prompt="Quando memoização ajuda?",
        )
        old_lesson_hits = self.db.search("Fatorial", types=["lesson"])
        new_lesson_hits = self.db.search("Memoizacao", types=["lesson"])
        self.assertEqual(old_lesson_hits, [])
        self.assertEqual(len(new_lesson_hits), 1)

        # Special characters & empty queries never raise FTS5 syntax errors
        self.assertIsInstance(self.db.search("C++"), list)
        self.assertTrue(any(h["entity_type"] == "chat" for h in self.db.search("ponteiros C++")))
        self.assertIsInstance(self.db.search('SELECT * FROM "users" (broken'), list)
        self.assertEqual(self.db.search("   "), [])

        # Track A FSRS state untouched by searches
        card_after = self.db.get_card(card_id)
        self.assertEqual(card_after["stability"], card_before["stability"])
        self.assertEqual(card_after["difficulty"], card_before["difficulty"])
        self.assertEqual(card_after["reps"], card_before["reps"])

    def test_fts5_cascade_delete_and_legacy_db_backfill(self) -> None:
        self._seed_grounded_topic("cleanup", "Cleanup Topic")
        self.db.add_concept("cleanup", "c1", "Concept 1")
        self.db.add_chat_message("cleanup", "c1", "user", "Mensagem temporária xpto123")
        self.assertEqual(len(self.db.search("xpto123")), 1)

        # Cascade delete topic -> triggers on topics must purge FTS rows too
        self.db.conn.execute("DELETE FROM topics WHERE slug = ?", ("cleanup",))
        self.db.conn.commit()
        self.assertEqual(self.db.search("xpto123"), [])
        self.assertEqual(self.db.search("recursivas"), [])

        # Simulate a legacy database created before FTS5 existed (user_version == 0)
        legacy_path = Path(self.tmpdir.name) / "legacy.db"
        conn = sqlite3.connect(str(legacy_path))
        conn.executescript(
            """
            CREATE TABLE topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                mode TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                source TEXT NOT NULL,
                claim TEXT NOT NULL,
                url_or_ref TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE concepts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                slug TEXT NOT NULL,
                title TEXT NOT NULL,
                stage TEXT NOT NULL DEFAULT 'unseen',
                needs_review INTEGER NOT NULL DEFAULT 0,
                confusable_group TEXT NOT NULL DEFAULT '',
                auto_explain_streak INTEGER NOT NULL DEFAULT 0,
                retest_due_at TEXT,
                updated_at TEXT NOT NULL,
                UNIQUE(topic_id, slug)
            );
            INSERT INTO topics (slug, title, mode, created_at)
            VALUES ('old', 'Legacy Topic', 'general', '2026-01-01T00:00:00+00:00');
            INSERT INTO facts (topic_id, source, claim, url_or_ref, created_at)
            VALUES (1, 'Livro Antigo', 'Informação histórica sobre normalização', '', '2026-01-01T00:00:00+00:00');
            """
        )
        conn.commit()
        conn.close()

        migrated = TutorDB(legacy_path)
        try:
            hits = migrated.search("normalizacao")
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]["entity_type"], "fact")
            version = migrated.conn.execute("PRAGMA user_version").fetchone()[0]
            self.assertGreaterEqual(version, 1)
        finally:
            migrated.close()

        # Re-opening must not duplicate FTS entries
        reopened = TutorDB(legacy_path)
        try:
            self.assertEqual(len(reopened.search("normalizacao")), 1)
        finally:
            reopened.close()

    def test_cli_http_and_mcp_surface_for_search_and_dag_ctes(self) -> None:
        self._seed_grounded_topic("net", "Networking")
        self.db.add_concept("net", "ip", "IP Addressing")
        self.db.add_concept("net", "tcp", "TCP Handshake", prereqs=["ip"])
        self.db.log_attempt(
            "net",
            "tcp",
            track="transfer",
            prompt="Explique o 3-way handshake",
            user_answer="Confundi SYN com FIN",
            passed=False,
            confidence="sure",
            failure_note="Misturou abertura SYN com encerramento FIN",
        )

        # CLI: search, prereq-chain, next-concept
        for args, expected_key in [
            (["--db", str(self.db_path), "search", "SYN", "--failed-only"], "results"),
            (["--db", str(self.db_path), "prereq-chain", "--topic", "net", "--concept", "tcp"], "prereq_chain"),
            (["--db", str(self.db_path), "next-concept", "--topic", "net"], "concepts"),
        ]:
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = cli_main(args)
            self.assertEqual(code, 0)
            payload = json.loads(buf.getvalue())
            self.assertIn(expected_key, payload)

        # HTTP endpoints
        server = create_server(self.db, host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/search?q=SYN&failed_only=1") as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(data["results"]), 1)
                self.assertEqual(data["results"][0]["entity_type"], "attempt")

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/next-concept?topic=net") as resp:
                nxt = json.loads(resp.read().decode("utf-8"))
                self.assertEqual([c["slug"] for c in nxt["concepts"]], ["ip"])

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/concept?topic=net&concept=tcp") as resp:
                detail = json.loads(resp.read().decode("utf-8"))
                self.assertEqual([n["slug"] for n in detail["prereq_chain"]], ["ip"])
                self.assertEqual(detail["blocked_dependents"], [])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

        # MCP: my_ai_teacher_search tool & enriched my_ai_teacher_concept_detail
        tools_resp = handle_rpc_request(self.db, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        assert tools_resp is not None
        tool_names = {t["name"] for t in tools_resp["result"]["tools"]}
        self.assertIn("my_ai_teacher_search", tool_names)

        search_resp = handle_rpc_request(
            self.db,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "my_ai_teacher_search", "arguments": {"query": "SYN", "failed_only": True}},
            },
        )
        assert search_resp is not None
        self.assertFalse(search_resp["result"]["isError"])
        search_payload = json.loads(search_resp["result"]["content"][0]["text"])
        self.assertEqual(len(search_payload["results"]), 1)


if __name__ == "__main__":
    unittest.main()
