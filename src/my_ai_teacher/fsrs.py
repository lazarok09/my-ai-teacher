"""Pure-Python FSRS-5 (Free Spaced Repetition Scheduler) implementation.

Implements the DSR (Difficulty, Stability, Retrievability) memory model with
default FSRS-5 parameters. Strictly intended for Track A stationary atomic
retrieval items so stability and difficulty remain mathematically valid.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import IntEnum


class Rating(IntEnum):
    AGAIN = 1
    HARD = 2
    GOOD = 3
    EASY = 4


# Default FSRS-5 parameter vector (19 weights)
DEFAULT_WEIGHTS: tuple[float, ...] = (
    0.40255,  # w0: initial stability for Again
    1.18385,  # w1: initial stability for Hard
    3.173,    # w2: initial stability for Good
    15.69105, # w3: initial stability for Easy
    7.1949,   # w4: initial difficulty base
    0.5345,   # w5: initial difficulty grade slope
    1.4604,   # w6: difficulty delta per grade step
    0.0046,   # w7: difficulty mean reversion weight
    1.54575,  # w8: recall stability factor
    0.1192,   # w9: recall stability decay exponent
    1.01925,  # w10: recall retrievability factor
    1.9395,   # w11: lapse stability base
    0.11,     # w12: lapse difficulty exponent
    0.29605,  # w13: lapse stability exponent
    2.2698,   # w14: lapse retrievability factor
    0.2315,   # w15: hard penalty
    2.9898,   # w16: easy bonus
    0.51655,  # w17: same-day stability factor
    0.6621,   # w18: same-day stability offset
)

DECAY = -0.5
FACTOR = 19.0 / 81.0
MIN_STABILITY = 0.1
MAX_INTERVAL_DAYS = 36500


@dataclass(frozen=True)
class CardState:
    stability: float = 0.0
    difficulty: float = 0.0
    reps: int = 0
    lapses: int = 0
    state: str = "new"  # new | learning | review | relearning
    last_review: datetime | None = None
    due_at: datetime | None = None


def _clamp_difficulty(d: float) -> float:
    return min(10.0, max(1.0, d))


def _initial_stability(rating: Rating, w: tuple[float, ...]) -> float:
    return max(MIN_STABILITY, w[int(rating) - 1])


def _initial_difficulty(rating: Rating, w: tuple[float, ...]) -> float:
    d0 = w[4] - math.exp(w[5] * (int(rating) - 1)) + 1.0
    return _clamp_difficulty(d0)


def retrievability(elapsed_days: float, stability: float) -> float:
    """Probability of recall after `elapsed_days` given `stability`."""
    if stability <= 0.0:
        return 0.0
    if elapsed_days <= 0.0:
        return 1.0
    return (1.0 + FACTOR * (elapsed_days / stability)) ** DECAY


def next_interval_days(stability: float, desired_retention: float = 0.9) -> int:
    """Optimal whole-day interval until recall probability drops to `desired_retention`."""
    if not (0.5 <= desired_retention < 1.0):
        raise ValueError("desired_retention must be in [0.5, 1.0)")
    raw = (stability / FACTOR) * (desired_retention ** (1.0 / DECAY) - 1.0)
    return min(MAX_INTERVAL_DAYS, max(1, round(raw)))


def _next_difficulty(d: float, rating: Rating, w: tuple[float, ...]) -> float:
    delta = -w[6] * (int(rating) - 3)
    d_linear = d + delta * ((10.0 - d) / 9.0)
    # Mean reversion toward D0(Easy) prevents Ease Hell
    d0_easy = _initial_difficulty(Rating.EASY, w)
    d_next = w[7] * d0_easy + (1.0 - w[7]) * d_linear
    return _clamp_difficulty(d_next)


def _next_recall_stability(
    d: float, s: float, r: float, rating: Rating, w: tuple[float, ...]
) -> float:
    hard_penalty = w[15] if rating == Rating.HARD else 1.0
    easy_bonus = w[16] if rating == Rating.EASY else 1.0
    growth = (
        math.exp(w[8])
        * (11.0 - d)
        * (s ** (-w[9]))
        * (math.exp(w[10] * (1.0 - r)) - 1.0)
        * hard_penalty
        * easy_bonus
    )
    return max(MIN_STABILITY, s * (1.0 + growth))


def _next_forget_stability(
    d: float, s: float, r: float, w: tuple[float, ...]
) -> float:
    s_fail = (
        w[11]
        * (d ** (-w[12]))
        * (((s + 1.0) ** w[13]) - 1.0)
        * math.exp(w[14] * (1.0 - r))
    )
    return max(MIN_STABILITY, min(s, s_fail))


def _same_day_stability(s: float, rating: Rating, w: tuple[float, ...]) -> float:
    return max(MIN_STABILITY, s * math.exp(w[17] * (int(rating) - 3 + w[18])))


def review_card(
    card: CardState,
    rating: Rating | int,
    now: datetime | None = None,
    desired_retention: float = 0.9,
    weights: tuple[float, ...] = DEFAULT_WEIGHTS,
) -> CardState:
    """Compute the next FSRS-5 state after a single atomic recall review."""
    try:
        r_enum = Rating(int(rating))
    except ValueError as exc:
        raise ValueError(f"Invalid FSRS rating {rating!r}; expected 1..4") from exc

    ts = now or datetime.now(timezone.utc)
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)

    if card.reps == 0 or card.stability <= 0.0:
        s_new = _initial_stability(r_enum, weights)
        d_new = _initial_difficulty(r_enum, weights)
        # In FSRS-5 / Anki, rating Again on a brand-new card keeps it in
        # initial learning rather than counting a review lapse.
        lapses = card.lapses
        state = "learning" if r_enum == Rating.AGAIN else "review"
        due = (
            ts + timedelta(minutes=10)
            if r_enum == Rating.AGAIN
            else ts + timedelta(days=next_interval_days(s_new, desired_retention))
        )
        return CardState(
            stability=round(s_new, 6),
            difficulty=round(d_new, 6),
            reps=card.reps + 1,
            lapses=lapses,
            state=state,
            last_review=ts,
            due_at=due,
        )

    elapsed = (
        max(0.0, (ts - card.last_review).total_seconds() / 86400.0)
        if card.last_review is not None
        else 0.0
    )
    r_now = retrievability(elapsed, card.stability)
    d_new = _next_difficulty(card.difficulty, r_enum, weights)

    if elapsed < 1.0:
        # FSRS-5 short-term / same-day stability applies to all ratings,
        # including Again, with a non-decreasing floor for Good/Easy (G >= 3).
        s_new = _same_day_stability(card.stability, r_enum, weights)
        if r_enum in (Rating.GOOD, Rating.EASY):
            s_new = max(card.stability, s_new)
        if r_enum == Rating.AGAIN:
            lapses = card.lapses + (1 if card.state == "review" else 0)
            state = "learning" if card.state == "learning" else "relearning"
            due = ts + timedelta(minutes=10)
        else:
            lapses = card.lapses
            state = "review"
            due = ts + timedelta(days=next_interval_days(s_new, desired_retention))
    elif r_enum == Rating.AGAIN:
        s_new = _next_forget_stability(card.difficulty, card.stability, r_now, weights)
        lapses = card.lapses + (1 if card.state == "review" else 0)
        state = "relearning"
        due = ts + timedelta(minutes=10)
    else:
        s_new = _next_recall_stability(
            card.difficulty, card.stability, r_now, r_enum, weights
        )
        lapses = card.lapses
        state = "review"
        due = ts + timedelta(days=next_interval_days(s_new, desired_retention))

    return CardState(
        stability=round(s_new, 6),
        difficulty=round(d_new, 6),
        reps=card.reps + 1,
        lapses=lapses,
        state=state,
        last_review=ts,
        due_at=due,
    )
