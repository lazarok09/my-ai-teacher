import unittest
from datetime import datetime, timedelta, timezone

from desira.fsrs import CardState, Rating, retrievability, review_card


class TestFSRS5(unittest.TestCase):
    def test_first_review_intervals_increase_with_rating(self) -> None:
        now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
        base = CardState()

        r_again = review_card(base, Rating.AGAIN, now)
        r_hard = review_card(base, Rating.HARD, now)
        r_good = review_card(base, Rating.GOOD, now)
        r_easy = review_card(base, Rating.EASY, now)

        self.assertLess(r_again.stability, r_hard.stability)
        self.assertLess(r_hard.stability, r_good.stability)
        self.assertLess(r_good.stability, r_easy.stability)
        self.assertEqual(r_again.lapses, 1)
        self.assertEqual(r_good.lapses, 0)
        self.assertGreaterEqual(r_good.due_at, now + timedelta(days=1))

    def test_stability_grows_across_successful_spaced_reviews(self) -> None:
        t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        state = review_card(CardState(), Rating.GOOD, t0)
        s1 = state.stability

        t1 = state.due_at
        state2 = review_card(state, Rating.GOOD, t1)
        s2 = state2.stability

        t2 = state2.due_at
        state3 = review_card(state2, Rating.GOOD, t2)
        s3 = state3.stability

        self.assertGreater(s2, s1)
        self.assertGreater(s3, s2)
        self.assertEqual(state3.reps, 3)

    def test_lapse_reduces_stability_and_increments_lapses(self) -> None:
        t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        s1 = review_card(CardState(), Rating.GOOD, t0)
        s2 = review_card(s1, Rating.GOOD, s1.due_at)
        lapsed = review_card(s2, Rating.AGAIN, s2.due_at)

        self.assertLess(lapsed.stability, s2.stability)
        self.assertEqual(lapsed.lapses, 1)
        self.assertGreaterEqual(lapsed.difficulty, 1.0)
        self.assertLessEqual(lapsed.difficulty, 10.0)

    def test_difficulty_stays_clamped_within_bounds(self) -> None:
        now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        state = CardState()
        for _ in range(25):
            state = review_card(state, Rating.AGAIN, now)
            now += timedelta(days=1)
        self.assertLessEqual(state.difficulty, 10.0)
        self.assertGreaterEqual(state.difficulty, 1.0)

        for _ in range(25):
            state = review_card(state, Rating.EASY, now)
            now += timedelta(days=10)
        self.assertLessEqual(state.difficulty, 10.0)
        self.assertGreaterEqual(state.difficulty, 1.0)

    def test_retrievability_matches_target_at_stability_interval(self) -> None:
        r0 = retrievability(elapsed_days=0.0, stability=10.0)
        r_at_s = retrievability(elapsed_days=10.0, stability=10.0)
        self.assertAlmostEqual(r0, 1.0, places=6)
        self.assertAlmostEqual(r_at_s, 0.9, places=4)

    def test_invalid_rating_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            review_card(CardState(), 5, datetime(2026, 12, 1, tzinfo=timezone.utc))


if __name__ == "__main__":
    unittest.main()
