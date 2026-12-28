"""Measure a signed gap against a stated reference, one observation at a time."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Iterator, Optional


def episode_bounds(gaps):
    """Return [low, high) of bands still supporting the original episode.

    The caller supplies one complete, consecutive path. low >= high means
    no band qualifies. A later restart cannot reopen this episode.
    """
    path = iter(gaps)
    first = next(path, None)
    if first is None or not first.is_finite():
        raise ValueError("A complete finite path is required.")
    direction = 1 if first >= 0 else -1
    low, high, previous = Decimal(0), abs(first), abs(first)
    for gap in path:
        if gap is None or not gap.is_finite():
            raise ValueError("A complete finite path is required.")
        low = max(low, -direction * gap)
        high = min(high, max(previous, abs(gap)))
        previous = abs(gap)
    return low, high


def support(gaps, lower, upper):
    """Uniform share of a tolerance range for which the episode stays open."""
    if not (lower.is_finite() and upper.is_finite() and 0 <= lower < upper):
        raise ValueError("Expected finite limits with 0 <= lower < upper.")
    low, high = episode_bounds(gaps)
    return max(Decimal(0), min(upper, high) - max(lower, low)) / (upper - lower)


@dataclass(frozen=True)
class Reading:
    gap: Optional[Decimal]
    status: str
    run: int
    retained: Optional[Decimal]


def track(gaps: Iterable[Optional[Decimal]], threshold: Decimal) -> Iterator[Reading]:
    """Count consecutive material quarters. Two small readings confirm a fade.

    Retention uses the first material gap as a fixed reference across the study.
    A missing quarter interrupts the run and cannot count toward confirmation.
    """
    if not threshold.is_finite() or threshold < 0:
        raise ValueError("Threshold must be finite and non-negative.")
    initial = None
    direction = run = small = 0
    for gap in gaps:
        if gap is None:
            run = small = 0
            yield Reading(None, "Missing", 0, None)
            continue
        if not gap.is_finite():
            raise ValueError("A gap must be finite or missing.")
        if abs(gap) > threshold:
            if initial is None:
                initial = gap
            sign = 1 if gap > 0 else -1
            if direction == -sign:
                status, run = "Reversed", 1
            elif direction == sign:
                status = "Continuing" if run else "Resumed"
                run += 1
            else:
                status, run = "New run", 1
            direction, small = sign, 0
        else:
            run = 0
            if not direction:
                status = "Within band"
            elif small == 0:
                status, small = "Possible fade", 1
            else:
                status, direction, small = "Fade confirmed", 0, 0
        retained = 100 * gap / initial if initial is not None else None
        yield Reading(gap, status, run, retained)
