"""2.7.0 (#644): the Resolved tab filtered by resolved date - Last 3/6/9 months (default 3), this/last/2-years-ago Fiscal
Year, All. BR-REM-RES-001/002."""
import datetime as dt

import pytest

from fmpoc.models import Reminder
from fmpoc.services import reminders as _reminders

TODAY = dt.date(2027, 3, 15)       # in the base FY2027 (2026-07-01 - 2027-06-30)


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def resolved_on(env, title, day):
    r = env.bm.post("/api/reminders", {"scope": "ORGANIZATION", "title": title, "due_date": TODAY.isoformat()}).json()
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    with env.app.state.session_factory() as db:          # pretend it was resolved then (noon UTC: same local date)
        db.get(Reminder, r["id"]).resolved_at = dt.datetime.combine(day, dt.time(12))
        db.commit()


def titles(c, rng=None):
    return [i["title"] for i in c.get("/api/reminders?view=resolved" + (f"&range={rng}" if rng else "")).json()]


@pytest.fixture()
def four(env, base):
    for t, d in (("2 months", dt.date(2027, 1, 10)), ("4 months", dt.date(2026, 11, 10)),
                 ("13 months", dt.date(2026, 2, 10)), ("26 months", dt.date(2025, 1, 10))):
        resolved_on(env, t, d)


def test_last_months_default_three(env, base, four):
    assert titles(env.bm) == ["2 months"] == titles(env.bm, "3m")
    assert titles(env.bm, "6m") == ["2 months", "4 months"] == titles(env.bm, "9m")
    assert titles(env.bm, "all") == ["2 months", "4 months", "13 months", "26 months"]
    assert env.bm.get("/api/reminders?view=resolved&range=1y").status_code == 422


def test_fiscal_years_including_a_july_start(env, base, four):
    env.fy("2026", "2025-07-01", "2026-06-30")
    env.fy("2025", "2024-07-01", "2025-06-30")
    ranges = {x["key"]: x for x in env.bm.get("/api/reminders/resolved-ranges").json()}
    assert ranges["fy_this"]["label"] == "This year (FY2027)" and ranges["fy_this"]["from"] == "2026-07-01"
    assert ranges["fy_last"]["label"] == "Last year (FY2026)" and ranges["fy_2"]["to"] == "2025-06-30"
    assert ranges["3m"]["from"] == "2026-12-15" and list(ranges)[-1] == "all"
    assert titles(env.bm, "fy_this") == ["2 months", "4 months"]
    assert titles(env.bm, "fy_last") == ["13 months"]
    assert titles(env.bm, "fy_2") == ["26 months"]


def test_years_not_in_the_app_are_hidden(env, base):
    keys = [x["key"] for x in env.bm.get("/api/reminders/resolved-ranges").json()]
    assert keys == ["3m", "6m", "9m", "fy_this", "all"]
    assert env.bm.get("/api/reminders?view=resolved&range=fy_last").status_code == 422
    # other tabs ignore the range
    assert env.bm.get("/api/reminders?view=due&range=fy_last").status_code == 200
