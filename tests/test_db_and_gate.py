import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from desira.db import TutorDB
from desira.fsrs import Rating
from desira.gate import (
    ValidationError,
    validate_concept_promotion,
    validate_dag,
    validate_quiz_item,
)


class TestDBAndGates(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "tutor.db"
        self.db = TutorDB(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.tmpdir.cleanup()

    def test_dag_requires_two_distinct_grounded_sources(self) -> None:
        self.db.init_topic("raft", "Raft Consensus", mode="technical")
        self.db.add_concept("raft", "logs", "Replicated Logs")
        self.db.add_fact("raft", "Ongaro & Ousterhout (2014)", "Raft decomposes consensus")

        report = validate_dag(self.db, "raft")
        self.assertFalse(report.ok)
        self.assertTrue(any("2" in err for err in report.errors))

        self.db.add_fact("raft", "MIT 6.5840", "Lab 3 Raft implementation")
        report_ok = validate_dag(self.db, "raft")
        self.assertTrue(report_ok.ok, report_ok.errors)

    def test_dag_rejects_cycles(self) -> None:
        self.db.init_topic("math", "Linear Algebra", mode="general")
        self.db.add_fact("math", "Strang", "Vector spaces")
        self.db.add_fact("math", "Axler", "Linear Maps")
        self.db.add_concept("math", "a", "Concept A")
        self.db.add_concept("math", "b", "Concept B", prereqs=["a"])
        # Inject cycle A -> B -> A directly
        self.db.add_prereq("math", "a", "b")

        report = validate_dag(self.db, "math")
        self.assertFalse(report.ok)
        self.assertTrue(any("cycle" in err.lower() for err in report.errors))

    def test_mastery_promotion_requires_two_non_guess_unaided_transfers(self) -> None:
        self.db.init_topic("sql", "SQL Indexing", mode="technical")
        self.db.add_fact("sql", "Use The Index, Luke", "B-Tree traversal")
        self.db.add_fact("sql", "PostgreSQL Docs", "Index scans")
        self.db.add_concept("sql", "btree", "B-Tree Indexes")

        # Guess pass does NOT count as solid transfer
        self.db.log_attempt(
            "sql",
            "btree",
            track="transfer",
            prompt="Transfer 1",
            user_answer="I think composite index order matters",
            passed=True,
            confidence="guess",
        )
        gate_after_guess = validate_concept_promotion(self.db, "sql", "btree", "mastered")
        self.assertFalse(gate_after_guess.ok)

        # Two real non-guess transfers unlock mastered
        self.db.log_attempt(
            "sql",
            "btree",
            track="transfer",
            prompt="Transfer 1",
            user_answer="Leftmost prefix rule explains why (a,b) helps WHERE a=? AND b=?",
            passed=True,
            confidence="sure",
        )
        self.db.log_attempt(
            "sql",
            "btree",
            track="transfer",
            prompt="Transfer 2",
            user_answer="Range on first column stops equality lookup on second column",
            passed=True,
            confidence="unsure",
        )
        gate_ok = validate_concept_promotion(self.db, "sql", "btree", "mastered")
        self.assertTrue(gate_ok.ok, gate_ok.errors)

    def test_high_confidence_error_flags_retest_and_blocks_mastery_until_resolved(self) -> None:
        self.db.init_topic("phys", "Mechanics", mode="general")
        self.db.add_fact("phys", "Halliday", "Newton laws")
        self.db.add_fact("phys", "MIT 8.01", "Dynamics")
        self.db.add_concept("phys", "inertia", "Newton's First Law")

        # Log 2 prior passes then a high-confidence mistake
        self.db.log_attempt("phys", "inertia", "transfer", "T1", "ans1", True, "sure")
        self.db.log_attempt("phys", "inertia", "transfer", "T2", "ans2", True, "sure")
        self.db.log_attempt(
            "phys",
            "inertia",
            "quiz",
            "Q1",
            "Motion requires continuous force",
            False,
            "sure",
            failure_note="Confused velocity with acceleration",
        )

        concept = self.db.get_concept("phys", "inertia")
        self.assertEqual(concept["needs_review"], 1)
        self.assertIsNotNone(concept["retest_due_at"])

        gate_blocked = validate_concept_promotion(self.db, "phys", "inertia", "mastered")
        self.assertFalse(gate_blocked.ok)

    def test_track_b_failure_never_corrupts_track_a_fsrs_state(self) -> None:
        self.db.init_topic("py", "Python Async", mode="technical")
        self.db.add_fact("py", "PEP 492", "Coroutines")
        self.db.add_fact("py", "Python Docs", "asyncio event loop")
        self.db.add_concept("py", "loop", "Event Loop")

        card_id = self.db.add_card("py", "loop", "What blocks the asyncio loop?", "CPU-bound or sync I/O")
        t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        reviewed = self.db.review_card(card_id, Rating.GOOD, now=t0)
        stability_before = reviewed["stability"]
        difficulty_before = reviewed["difficulty"]

        # Fail Track B transfer & quiz attempts
        self.db.log_attempt("py", "loop", "transfer", "Refactor sync call", "used time.sleep", False, "sure")
        self.db.log_attempt("py", "loop", "quiz", "Quiz Q1", "option B", False, "unsure")

        card_after = self.db.get_card(card_id)
        self.assertEqual(card_after["stability"], stability_before)
        self.assertEqual(card_after["difficulty"], difficulty_before)
        # Concept IS flagged for review, without touching FSRS card math
        concept = self.db.get_concept("py", "loop")
        self.assertEqual(concept["needs_review"], 1)

    def test_auto_explain_fade_out_after_two_consecutive_passes(self) -> None:
        self.db.init_topic("net", "TCP", mode="technical")
        self.db.add_fact("net", "RFC 9293", "TCP spec")
        self.db.add_fact("net", "Kurose & Ross", "Transport layer")
        self.db.add_concept("net", "cwnd", "Congestion Window")

        self.db.log_attempt("net", "cwnd", "self_explain", "Why slow start doubles?", "ACKs per RTT", True, "sure")
        self.assertEqual(self.db.get_concept("net", "cwnd")["auto_explain_streak"], 1)

        self.db.log_attempt("net", "cwnd", "self_explain", "Why halve on loss?", "Avoid collapse", True, "sure")
        c = self.db.get_concept("net", "cwnd")
        self.assertEqual(c["auto_explain_streak"], 2)
        self.assertTrue(c["auto_explain_faded"])

    def test_quiz_validator_enforces_three_options_default_and_refutations(self) -> None:
        # 4 options rejected in standard mode
        with self.assertRaises(ValidationError):
            validate_quiz_item(
                options=["A", "B", "C", "D"],
                correct_index=0,
                refutations={"1": "r1", "2": "r2", "3": "r3"},
                exam_mode="standard",
            )

        # Missing refutation for a distractor rejected
        with self.assertRaises(ValidationError):
            validate_quiz_item(
                options=["A", "B", "C"],
                correct_index=0,
                refutations={"1": "why B is wrong"},
                exam_mode="standard",
            )

        # Valid 3-option standard quiz passes
        validate_quiz_item(
            options=["A", "B", "C"],
            correct_index=0,
            refutations={"1": "why B is wrong", "2": "why C is wrong"},
            exam_mode="standard",
        )

        # Valid 5-option exam_enem quiz passes
        validate_quiz_item(
            options=["A", "B", "C", "D", "E"],
            correct_index=2,
            refutations={"0": "r0", "1": "r1", "3": "r3", "4": "r4"},
            exam_mode="exam_enem",
        )


if __name__ == "__main__":
    unittest.main()
