import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from my_ai_teacher.cli import main as cli_main
from my_ai_teacher.db import TutorDB
from my_ai_teacher.server import create_server


class TestLocalhostServerAndCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "tutor.db"
        self.db = TutorDB(self.db_path)
        self.db.init_topic("sql", "SQL Indexing", mode="technical")
        self.db.add_fact("sql", "Use The Index, Luke", "B-Tree index mechanics")
        self.db.add_fact("sql", "PostgreSQL Docs", "Index types")
        self.db.add_concept("sql", "btree", "B-Tree Index", confusable_group="indexes")
        self.db.promote_concept("sql", "btree", "mapped", force=True)
        self.card_id = self.db.add_card("sql", "btree", "What structure backs default Postgres indexes?", "B-Tree")
        self.quiz_id = self.db.add_quiz_item(
            topic_slug="sql",
            concept_slug="btree",
            question="Which query CANNOT use a composite B-Tree index on (a, b) efficiently for an index seek?",
            options=[
                "WHERE a = 10 AND b = 20",
                "WHERE b = 20",
                "WHERE a = 10",
            ],
            correct_index=1,
            refutations={
                "0": "Both leading column 'a' and second column 'b' are constrained by equality, so the B-Tree seeks directly.",
                "2": "Constraining the leading column 'a' satisfies the leftmost-prefix rule of a B-Tree index.",
            },
            explanation="B-Tree composite indexes are ordered by the leading column first; filtering only on 'b' breaks leftmost prefix.",
        )

        self.server = create_server(self.db, host="127.0.0.1", port=0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.db.close()
        self.tmpdir.cleanup()

    def _get(self, path: str) -> tuple[int, str]:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as resp:
            return resp.status, resp.read().decode("utf-8")

    def _post(self, path: str, payload: dict) -> tuple[int, dict]:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_refuses_non_localhost_binding(self) -> None:
        with self.assertRaises(ValueError):
            create_server(self.db, host="0.0.0.0", port=0)

    def test_serves_html_ui_and_status(self) -> None:
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("my-ai-teacher", html)
        self.assertIn("Chute", html)

        status_api, body = self._get("/api/status")
        self.assertEqual(status_api, 200)
        data = json.loads(body)
        self.assertEqual(data["due_cards_count"], 1)
        self.assertEqual(len(data["topics"]), 1)

    def test_quiz_endpoint_hides_answer_key_and_returns_immediate_refutation(self) -> None:
        status, body = self._get("/api/quiz")
        self.assertEqual(status, 200)
        items = json.loads(body)["items"]
        self.assertEqual(len(items), 1)
        # Must NOT leak correct_index or refutations before submission
        self.assertNotIn("correct_index", items[0])
        self.assertNotIn("refutations", items[0])

        # Submit wrong answer with high confidence -> immediate refutation + retest scheduled
        s_post, res = self._post(
            "/api/quiz-answer",
            {"quiz_item_id": self.quiz_id, "selected_index": 0, "confidence": "sure"},
        )
        self.assertEqual(s_post, 200)
        self.assertFalse(res["passed"])
        self.assertTrue(res["hypercorrection_retest_scheduled"])
        self.assertIn("leading column", res["refutation"])

        # Submit right answer with guess -> false_positive_risk flagged
        s_post2, res2 = self._post(
            "/api/quiz-answer",
            {"quiz_item_id": self.quiz_id, "selected_index": 1, "confidence": "guess"},
        )
        self.assertEqual(s_post2, 200)
        self.assertTrue(res2["passed"])
        self.assertTrue(res2["false_positive_risk"])

    def test_fsrs_review_endpoint_persists_to_sqlite(self) -> None:
        _, due_body = self._get("/api/due")
        due = json.loads(due_body)["cards"]
        self.assertEqual(len(due), 1)

        s_rev, updated = self._post(
            "/api/review",
            {"card_id": self.card_id, "rating": 3},
        )
        self.assertEqual(s_rev, 200)
        self.assertGreater(updated["card"]["stability"], 0.0)
        self.assertEqual(updated["card"]["reps"], 1)

    def test_cli_end_to_end_commands(self) -> None:
        cli_db = Path(self.tmpdir.name) / "cli.db"
        rc = cli_main(["--db", str(cli_db), "init-topic", "--slug", "demo", "--title", "Demo", "--mode", "general"])
        self.assertEqual(rc, 0)
        rc = cli_main(["--db", str(cli_db), "add-fact", "--topic", "demo", "--source", "Book A", "--claim", "Fact 1"])
        self.assertEqual(rc, 0)
        rc = cli_main(["--db", str(cli_db), "add-fact", "--topic", "demo", "--source", "Book B", "--claim", "Fact 2"])
        self.assertEqual(rc, 0)
        rc = cli_main(["--db", str(cli_db), "add-concept", "--topic", "demo", "--slug", "c1", "--title", "Concept 1"])
        self.assertEqual(rc, 0)
        rc = cli_main(["--db", str(cli_db), "validate-dag", "--topic", "demo"])
        self.assertEqual(rc, 0)

    def test_post_csrf_protection_blocks_plain_text_and_cross_origin(self) -> None:
        url = f"http://127.0.0.1:{self.port}/api/review"
        body = json.dumps({"card_id": self.card_id, "rating": 3}).encode("utf-8")

        # 1. text/plain "simple request" must be blocked (415)
        req_plain = urllib.request.Request(
            url, data=body, headers={"Content-Type": "text/plain"}, method="POST"
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx1:
            urllib.request.urlopen(req_plain)
        self.assertEqual(ctx1.exception.code, 415)

        # 2. Foreign Origin must be blocked (403)
        req_origin = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Origin": "https://evil.example",
            },
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx2:
            urllib.request.urlopen(req_origin)
        self.assertEqual(ctx2.exception.code, 403)

        # 3. Cross-site Sec-Fetch-Site must be blocked (403)
        req_sfs = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Sec-Fetch-Site": "cross-site",
            },
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx3:
            urllib.request.urlopen(req_sfs)
        self.assertEqual(ctx3.exception.code, 403)

        # 4. Same-origin localhost POST succeeds
        req_ok = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Origin": f"http://127.0.0.1:{self.port}",
                "Sec-Fetch-Site": "same-origin",
            },
            method="POST",
        )
        with urllib.request.urlopen(req_ok) as resp:
            self.assertEqual(resp.status, 200)

    def test_interleaved_quiz_endpoint_mixes_seen_confusable_concepts(self) -> None:
        self.db.add_concept("sql", "hash", "Hash Index", confusable_group="indexes")
        self.db.promote_concept("sql", "hash", "mapped")
        self.db.add_quiz_item(
            "sql", "btree", "B-Tree Q2", ["A", "B", "C"], 0, {"1": "r1", "2": "r2"}, "exp"
        )
        self.db.add_quiz_item(
            "sql", "hash", "Hash Q1", ["A", "B", "C"], 0, {"1": "r1", "2": "r2"}, "exp"
        )
        self.db.add_quiz_item(
            "sql", "hash", "Hash Q2", ["A", "B", "C"], 0, {"1": "r1", "2": "r2"}, "exp"
        )

        status, body = self._get("/api/quiz?topic=sql&interleaved=1")
        self.assertEqual(status, 200)
        slugs = [it["concept_slug"] for it in json.loads(body)["items"]]
        self.assertEqual(slugs, ["btree", "hash", "btree", "hash"])


if __name__ == "__main__":
    unittest.main()
