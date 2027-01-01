# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

from datetime import datetime, timedelta, timezone

from conftest import feeding as f

TZ = timezone(timedelta(hours=1))


def make(times_breasts):
    return [
        f.Feeding(str(i), t, b, ml) for i, (t, b, ml) in enumerate(times_breasts)
    ]


def regular(now, every_h=3.0, days=3):
    out = []
    t = now - timedelta(days=days)
    i = 0
    while t <= now:
        out.append((t, "LR" if i % 2 else "RL", 80))
        t += timedelta(hours=every_h)
        i += 1
    return make(out)


def test_clean_breasts():
    assert f.clean_breasts("rl") == "RL"
    assert f.clean_breasts("LLX") == "L"
    assert f.clean_breasts(None) == ""


def test_next_breast_is_other_than_last_start():
    now = datetime(2026, 12, 17, 22, 0, tzinfo=TZ)
    log = make([(now - timedelta(hours=3), "LR", 80), (now, "RL", 70)])
    assert f.next_breast(log) == "L"
    log = make([(now - timedelta(hours=3), "L", 80), (now, "", 90)])
    assert f.next_breast(log) == "R"  # bottle-only feedings are skipped
    assert f.next_breast([]) is None


def test_prediction_follows_regular_rhythm():
    now = datetime(2026, 12, 17, 12, 0, tzinfo=TZ)
    log = regular(now)
    last = max(x.time for x in log)
    pred = f.predict_next(log, now, TZ)
    assert pred is not None
    assert abs((pred.expected - last) - timedelta(hours=3)) < timedelta(minutes=1)
    assert pred.start < pred.expected < pred.end


def test_prediction_needs_data():
    now = datetime(2026, 12, 17, 12, 0, tzinfo=TZ)
    assert f.predict_next([], now, TZ) is None
    assert f.predict_next(make([(now, "", 80)]), now, TZ) is None


def test_summary_counts_today():
    now = datetime(2026, 12, 17, 20, 0, tzinfo=TZ)
    log = make([
        (now.replace(hour=8), "LR", 80),
        (now.replace(hour=11), "", 90),
        (now.replace(hour=14), "R", 60),
        (now - timedelta(days=1), "L", 70),
    ])
    s = f.summary(log, now, TZ, nursing=True)
    assert s["today_ml"] == 230
    assert s["today_count"] == 3
    assert s["today_nursed"] == 2
    assert s["yesterday_ml"] == 70
    assert len(s["days"]) == 7 and s["days"][-1]["ml"] == 230
    assert s["next_breast"] == "L"
    assert f.summary(log, now, TZ, nursing=False)["next_breast"] is None


def test_summary_compares_yesterday_up_to_same_time():
    now = datetime(2026, 12, 18, 9, 30, tzinfo=TZ)
    y = now - timedelta(days=1)
    log = make([
        (y.replace(hour=0, minute=10), "", 60),  # counts
        (y.replace(hour=9, minute=30), "", 90),  # same minute: counts
        (y.replace(hour=12), "", 100),  # later yesterday: not compared
        (y.replace(hour=0, minute=0) - timedelta(hours=2), "", 50),  # the day before: not compared
        (now.replace(hour=7), "", 120),
    ])
    s = f.summary(log, now, TZ, nursing=False)
    assert s["yesterday_same_time_ml"] == 150
    assert s["yesterday_same_time_count"] == 2
    assert s["yesterday_ml"] == 250
    assert s["today_ml"] == 120


def _older_log():
    # Friday 1 January 2027, 02:00; one feeding every 6 hours for 30 days
    now = datetime(2027, 1, 1, 2, 0, tzinfo=TZ)
    return now, make([(now - timedelta(hours=6 * i), "L", 50) for i in range(4 * 30)])


def test_older_weeks_start_where_the_open_days_end():
    now, log = _older_log()
    weeks = f.older_weeks(log, now.date(), TZ)
    # open: 25.12. to today; the week of 21.12. only has its first four days here
    assert [(w["start"], w["end"]) for w in weeks[:2]] == [
        ("2026-12-21", "2026-12-24"), ("2026-12-14", "2026-12-20")
    ]
    assert (weeks[0]["days"], weeks[0]["count"], weeks[0]["ml"]) == (4, 16, 800)
    recent = f.between(log, now.date() - timedelta(days=f.OPEN_DAYS), now.date(), TZ)
    assert sum(w["count"] for w in weeks) + len(recent) == len(log)


def test_week_entries_match_the_total_and_rev_follows_edits():
    now, log = _older_log()
    week = f.older_weeks(log, now.date(), TZ)[1]
    items = f.between(
        log, datetime.fromisoformat(week["start"]).date(), datetime.fromisoformat(week["end"]).date(), TZ
    )
    assert len(items) == week["count"] and items[0].time > items[-1].time
    i = log.index(items[3])
    log[i] = f.Feeding(items[3].id, items[3].time, "R", items[3].ml)  # same totals, other side
    changed = f.older_weeks(log, now.date(), TZ)
    assert changed[1]["rev"] != week["rev"]
    assert changed[0]["rev"] == f.older_weeks(log, now.date(), TZ)[0]["rev"]


def test_no_older_weeks_without_old_entries():
    now, log = _older_log()
    assert f.older_weeks(log[:8], now.date(), TZ) == []
    assert f.older_weeks([], now.date(), TZ) == []
