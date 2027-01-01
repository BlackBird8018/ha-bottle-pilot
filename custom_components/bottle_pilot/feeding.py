# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Feeding log statistics and next-feeding prediction (no Home Assistant dependency)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, tzinfo
from statistics import median
from zlib import crc32

MIN_GAP = timedelta(minutes=30)
MAX_GAP = timedelta(hours=8)
NIGHT_START = 22  # night band 22:00-06:00
NIGHT_END = 6
RECENT_DAYS = 3  # these days count double
WINDOW_DAYS = 7
OPEN_DAYS = 7  # complete days the log shows one by one; older ones are sorted into weeks


@dataclass(frozen=True)
class Feeding:
    id: str
    time: datetime  # timezone aware
    breasts: str  # "", "L", "R", "LR" or "RL" in the order nursed
    ml: int

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "time": self.time.isoformat(),
            "breasts": self.breasts,
            "ml": self.ml,
        }


def clean_breasts(value: str | None) -> str:
    """Keep L/R in order, each once."""
    out = ""
    for ch in (value or "").upper():
        if ch in "LR" and ch not in out:
            out += ch
    return out


def is_night(t: datetime) -> bool:
    return t.hour >= NIGHT_START or t.hour < NIGHT_END


def _weighted_median(values: list[tuple[float, int]]) -> float | None:
    expanded = [v for v, w in values for _ in range(w)]
    return median(expanded) if expanded else None


def _quantile(sorted_values: list[float], q: float) -> float:
    if not sorted_values:
        return 0.0
    idx = min(len(sorted_values) - 1, max(0, round(q * (len(sorted_values) - 1))))
    return sorted_values[idx]


def gaps(feedings: list[Feeding], now: datetime) -> list[tuple[datetime, timedelta]]:
    """Gaps between consecutive feedings of the last WINDOW_DAYS days.

    Returns (start of the gap, gap length); implausible gaps are dropped.
    """
    since = now - timedelta(days=WINDOW_DAYS)
    times = sorted(f.time for f in feedings if f.time >= since)
    out = []
    for a, b in zip(times, times[1:]):
        g = b - a
        if MIN_GAP <= g <= MAX_GAP:
            out.append((a, g))
    return out


@dataclass(frozen=True)
class Prediction:
    start: datetime
    end: datetime
    expected: datetime


def predict_next(feedings: list[Feeding], now: datetime, tz: tzinfo) -> Prediction | None:
    """Expected window of the next feeding.

    Median gap of the same band (day or night) as the last feeding; the last
    RECENT_DAYS days count double. Window = median +/- half the spread.
    """
    if not feedings:
        return None
    last = max(f.time for f in feedings)
    all_gaps = gaps(feedings, now)
    if not all_gaps:
        return None
    band = is_night(last.astimezone(tz))
    same = [(a, g) for a, g in all_gaps if is_night(a.astimezone(tz)) == band]
    use = same if len(same) >= 3 else all_gaps
    recent = now - timedelta(days=RECENT_DAYS)
    mins = [(g.total_seconds() / 60, 2 if a >= recent else 1) for a, g in use]
    mid = _weighted_median(mins)
    if mid is None:
        return None
    ordered = sorted(v for v, _ in mins)
    spread = (_quantile(ordered, 0.75) - _quantile(ordered, 0.25)) / 2
    half = max(15.0, min(60.0, spread))
    expected = last + timedelta(minutes=mid)
    return Prediction(
        expected - timedelta(minutes=half), expected + timedelta(minutes=half), expected
    )


def next_breast(feedings: list[Feeding]) -> str | None:
    """Suggest the side to start with: the other one than last time's first."""
    for f in sorted(feedings, key=lambda f: f.time, reverse=True):
        if f.breasts:
            return "R" if f.breasts[0] == "L" else "L"
    return None


def day_totals(
    feedings: list[Feeding], today: date, tz: tzinfo, days: int = WINDOW_DAYS
) -> list[dict]:
    totals = {today - timedelta(days=i): [0, 0] for i in range(days)}
    for f in feedings:
        d = f.time.astimezone(tz).date()
        if d in totals:
            totals[d][0] += f.ml
            totals[d][1] += 1
    return [
        {"date": d.isoformat(), "ml": v[0], "count": v[1]}
        for d, v in sorted(totals.items())
    ]


def between(feedings: list[Feeding], first: date, last: date, tz: tzinfo) -> list[Feeding]:
    """Feedings of the days first to last (both included), newest first."""
    return sorted(
        (f for f in feedings if first <= f.time.astimezone(tz).date() <= last),
        key=lambda f: f.time,
        reverse=True,
    )


def older_weeks(feedings: list[Feeding], today: date, tz: tzinfo) -> list[dict]:
    """Totals per calendar week (from Monday) of everything older than the open days.

    The newest week ends where the open days begin, so nothing shows up twice.
    rev changes whenever an entry of the week changes: the card then loads it again.
    """
    last = today - timedelta(days=OPEN_DAYS + 1)
    weeks: dict[date, list[tuple[date, Feeding]]] = {}
    for f in sorted(feedings, key=lambda f: f.time):
        day = f.time.astimezone(tz).date()
        if day <= last:
            weeks.setdefault(day - timedelta(days=day.weekday()), []).append((day, f))
    return [
        {
            "start": monday.isoformat(),
            "end": min(monday + timedelta(days=6), last).isoformat(),
            "ml": sum(f.ml for _, f in items),
            "count": len(items),
            "days": len({day for day, _ in items}),
            "rev": crc32(repr([f.as_dict() for _, f in items]).encode()),
        }
        for monday, items in sorted(weeks.items(), reverse=True)
    ]


def _fmt_minutes(m: float | None) -> int | None:
    return round(m) if m is not None else None


def summary(feedings: list[Feeding], now: datetime, tz: tzinfo, nursing: bool) -> dict:
    """Everything the card's statistics view needs."""
    local_now = now.astimezone(tz)
    today = local_now.date()
    days = day_totals(feedings, today, tz)
    today_list = [f for f in feedings if f.time.astimezone(tz).date() == today]
    all_gaps = gaps(feedings, now)
    night = [g.total_seconds() / 60 for a, g in all_gaps if is_night(a.astimezone(tz))]
    day = [g.total_seconds() / 60 for a, g in all_gaps if not is_night(a.astimezone(tz))]
    every = [g.total_seconds() / 60 for _, g in all_gaps]
    pred = predict_next(feedings, now, tz)
    yesterday = days[-2]["ml"] if len(days) >= 2 else 0
    # yesterday up to the same wall-clock time, so the morning is not compared
    # with a whole day
    y_start = datetime.combine(today - timedelta(days=1), time.min, tz)
    y_until = datetime.combine(today - timedelta(days=1), local_now.timetz().replace(tzinfo=None), tz)
    y_list = [f for f in feedings if y_start <= f.time.astimezone(tz) <= y_until]
    return {
        "today_ml": sum(f.ml for f in today_list),
        "today_count": len(today_list),
        "today_nursed": sum(1 for f in today_list if f.breasts),
        "yesterday_ml": yesterday,
        "yesterday_same_time_ml": sum(f.ml for f in y_list),
        "yesterday_same_time_count": len(y_list),
        "gap_avg_min": _fmt_minutes(sum(every) / len(every)) if every else None,
        "gap_night_min": _fmt_minutes(sum(night) / len(night)) if night else None,
        "gap_day_min": _fmt_minutes(sum(day) / len(day)) if day else None,
        "days": days,
        "next": (
            {
                "start": pred.start.isoformat(),
                "end": pred.end.isoformat(),
                "expected": pred.expected.isoformat(),
            }
            if pred
            else None
        ),
        "next_breast": next_breast(feedings) if nursing else None,
        "last": max(feedings, key=lambda f: f.time).as_dict() if feedings else None,
    }
