"""2.7.0 (#642): repeat patterns for organization reminders. AC-REM-REP-001..004 (BR-REM-REP-001..003)."""
import calendar
import datetime as dt
from types import SimpleNamespace

import pytest

from fmpoc.services import reminders as rem

d = dt.date
TODAY = dt.date.today()


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(rem, "today", lambda: TODAY)


def series(unit, every=1, nth=None, days=None, only=False, count=None, until=None, start=None, n=12):
    """The first n due dates of a series starting on `start`, as resolving each occurrence would create them."""
    r = SimpleNamespace(repeat_unit=unit, repeat_every=every, repeat_nth=nth, repeat_weekdays=rem.mask_of(days),
                        repeat_weekdays_only=only, repeat_count=count, repeat_until=until, repeat_index=0)
    first = rem.first_pattern_date(r, start)
    r.repeat_anchor, r.due_date = first, rem.weekday_move(r, first)
    out = [r.due_date]
    while len(out) < n:
        nxt = rem.next_due(r)
        if nxt is None:
            break
        out.append(nxt)
        r.repeat_index += 1
        r.due_date = nxt
    return out


def last_weekday(y, m, wd):
    e = d(y, m, calendar.monthrange(y, m)[1])
    return e - dt.timedelta(days=(e.weekday() - wd) % 7)


def test_fourth_friday_and_last_monday_over_12_months():
    """AC-REM-REP-001."""
    fr = series("NTH_WEEKDAY", nth=4, days=[4], start=d(2027, 1, 1))
    assert fr[:3] == [d(2027, 1, 22), d(2027, 2, 26), d(2027, 3, 26)]
    assert len(fr) == 12 and all(x.weekday() == 4 and 22 <= x.day <= 28 for x in fr)
    assert [x.month for x in fr] == list(range(1, 13))
    mo = series("NTH_WEEKDAY", nth=-1, days=[0], start=d(2027, 1, 1))
    assert mo == [last_weekday(2027, m, 0) for m in range(1, 13)]
    assert mo[:2] == [d(2027, 1, 25), d(2027, 2, 22)]
    # every 3 months; a start after this month's fourth Friday begins next month
    q = series("NTH_WEEKDAY", every=3, nth=4, days=[4], start=d(2027, 1, 23), n=4)
    assert q == [d(2027, 2, 26), d(2027, 5, 28), d(2027, 8, 27), d(2027, 11, 26)]


def test_several_weekdays_and_month_end():
    """BR-REM-REP-001: the other patterns, counted from the anchor."""
    assert series("WEEKDAYS", days=[0, 3], start=d(2027, 1, 1), n=5) == [
        d(2027, 1, 4), d(2027, 1, 7), d(2027, 1, 11), d(2027, 1, 14), d(2027, 1, 18)]
    assert series("WEEKDAYS", every=2, days=[0, 3], start=d(2027, 1, 7), n=4) == [   # starts on a Thursday
        d(2027, 1, 7), d(2027, 1, 18), d(2027, 1, 21), d(2027, 2, 1)]
    ends = series("MONTH_END", start=d(2027, 1, 10))
    assert ends == [d(2027, m, calendar.monthrange(2027, m)[1]) for m in range(1, 13)]


def test_weekdays_only_moves_that_occurrence_and_the_next_is_back_on_the_pattern():
    """AC-REM-REP-002: a Saturday or Sunday occurrence is due the Friday before; no drift."""
    ends = series("MONTH_END", only=True, start=d(2027, 1, 1))
    assert ends[0] == d(2027, 1, 29)          # Sunday 31st -> Friday 29th
    assert ends[1] == d(2027, 2, 26)          # Sunday 28th -> Friday 26th
    assert ends[2] == d(2027, 3, 31)          # Wednesday: as is - not counted from the moved 26th
    assert ends[6] == d(2027, 7, 30)          # Saturday 31st -> Friday 30th
    assert ends[7] == d(2027, 8, 31)
    assert all(x.weekday() < 5 for x in ends)
    # the existing units move too (every month on the 2nd: 2027-01-02 is a Saturday)
    m = series("MONTH", only=True, start=d(2027, 1, 2), n=3)
    assert m == [d(2027, 1, 1), d(2027, 2, 2), d(2027, 3, 2)]


def test_end_after_n_times():
    """AC-REM-REP-004."""
    assert series("MONTH_END", count=3, start=d(2027, 1, 1), n=10) == [d(2027, 1, 31), d(2027, 2, 28), d(2027, 3, 31)]
    assert series("WEEK", count=1, start=d(2027, 1, 1), n=10) == [d(2027, 1, 1)]


def _mk(c, **kw):
    return c.post("/api/reminders", {"scope": "ORGANIZATION", "title": "Board packet", "due_date": "2027-01-01", **kw})


def test_the_api_stores_the_pattern_labels_it_and_starts_on_the_first_pattern_date(env):
    r = _mk(env.bm, repeat_every=1, repeat_unit="NTH_WEEKDAY", repeat_nth=4, repeat_weekdays=[4], repeat_count=12,
            repeat_weekdays_only=True)
    assert r.status_code == 201, r.text
    j = r.json()
    assert j["due_date"] == "2027-01-22" and j["next_due"] == "2027-02-26"
    assert j["repeat_label"] == "Repeats on the fourth Friday of every month, weekdays only, 12 times"
    assert (j["repeat_nth"], j["repeat_weekdays"], j["repeat_count"], j["repeat_weekdays_only"]) == (4, [4], 12, True)
    assert _mk(env.bm, repeat_every=2, repeat_unit="WEEKDAYS", repeat_weekdays=[3, 0]).json()["repeat_label"] == \
        "Repeats every 2 weeks on Monday and Thursday"
    assert _mk(env.bm, repeat_every=3, repeat_unit="MONTH_END", repeat_until="2027-12-31").json()["repeat_label"] == \
        "Repeats on the last day of every 3 months until 2027-12-31"
    assert _mk(env.bm, repeat_every=1, repeat_unit="MONTH", repeat_count=1).json()["repeat_label"] == \
        "Repeats every month, once"
    # editing only the text keeps the series; changing the pattern starts it again
    upd = {"scope": "ORGANIZATION", "title": "Board packet (agenda)", "due_date": j["due_date"], "repeat_every": 1,
           "repeat_unit": "NTH_WEEKDAY", "repeat_nth": 4, "repeat_weekdays": [4], "repeat_count": 12,
           "repeat_weekdays_only": True}
    x = env.bm.put(f"/api/reminders/{j['id']}", upd)
    assert x.status_code == 200, x.text
    assert x.json()["due_date"] == "2027-01-22" and x.json()["next_due"] == "2027-02-26"
    x = env.bm.put(f"/api/reminders/{j['id']}", {**upd, "repeat_nth": -1, "repeat_weekdays": [0]}).json()
    assert x["due_date"] == "2027-01-25" and x["repeat_label"].startswith("Repeats on the last Monday of every month")


def test_validation(env):
    bad = [
        ({"repeat_every": 1, "repeat_unit": "NTH_WEEKDAY", "repeat_weekdays": [4]}, "repeat_nth"),
        ({"repeat_every": 1, "repeat_unit": "NTH_WEEKDAY", "repeat_nth": 2, "repeat_weekdays": [1, 4]}, "repeat_nth"),
        ({"repeat_every": 1, "repeat_unit": "WEEKDAYS"}, "repeat_weekdays"),
        ({"repeat_every": 1, "repeat_unit": "WEEKDAYS", "repeat_weekdays": [4, 5], "repeat_weekdays_only": True},
         "repeat_weekdays_only"),
        ({"repeat_every": 1, "repeat_unit": "MONTH", "repeat_count": 3, "repeat_until": "2027-06-01"}, "repeat_count"),
        ({"repeat_every": 1, "repeat_unit": "MONTH", "repeat_nth": 2}, "repeat_unit"),
        ({"repeat_weekdays_only": True}, "repeat_unit"),
        ({"repeat_count": 2}, "repeat_unit"),
    ]
    for body, field in bad:
        r = _mk(env.bm, **body)
        assert r.status_code == 422, (body, r.text)
        assert any(e.get("field") == field for e in r.json()["error"].get("errors", [])), (body, r.text)
    # personal reminders still don't repeat
    r = env.bm.post("/api/reminders", {"scope": "PERSONAL", "title": "x", "due_date": "2027-01-01", "repeat_every": 1,
                                       "repeat_unit": "MONTH_END"})
    assert r.status_code == 422


def test_resolving_creates_the_next_pattern_occurrence_and_the_show_date_moves_with_it(env, app):
    """AC-REM-REP-003: show-days-before counts from the moved date; the next occurrence copies the pattern."""
    r = _mk(env.bm, repeat_every=1, repeat_unit="MONTH_END", repeat_weekdays_only=True, repeat_count=2,
            notify_days_before=3).json()
    assert r["due_date"] == "2027-01-29" and r["show_date"] == "2027-01-26"     # Sunday 31st -> Friday; 3 days before
    with app.state.session_factory() as db:                                   # make it due now, keeping the series
        from fmpoc.models import Reminder
        x = db.get(Reminder, r["id"])
        x.due_date, x.repeat_anchor = TODAY - dt.timedelta(days=1), d(2027, 1, 31)
        db.commit()
    assert env.bm.post(f"/api/reminders/{r['id']}/resolve", {}).status_code == 200
    n = [i for i in env.bm.get("/api/reminders?view=upcoming").json() if i["title"] == "Board packet"]
    assert len(n) == 1
    n = n[0]
    assert n["due_date"] == "2027-02-26" and n["show_date"] == "2027-02-23"
    assert n["repeat_label"] == "Repeats on the last day of every month, weekdays only, 2 times"
    assert n["next_due"] is None                                              # the second and last
