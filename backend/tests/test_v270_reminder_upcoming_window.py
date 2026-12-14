"""2.7.0 (#641): a per-user near-term window. Tabs Due - Upcoming (SOON, near-term) - Scheduled (UPCOMING) - Resolved;
BR-REM-SOON-001..007."""
import datetime as dt

import pytest

from fmpoc.services import reminders as _reminders

TODAY = dt.date(2026, 10, 1)


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def months(c, n):
    r = c.put("/api/me/preferences", {"reminder_soon_months": n})
    assert r.status_code == 200 and r.json()["reminder_soon_months"] == n, r.text


def titles(c, view):
    return [i["title"] for i in c.get(f"/api/reminders?view={view}").json()]


def mk(title, due, days=14, **kw):
    return {"scope": "ORGANIZATION", "title": title, "due_date": due, "notify_days_before": days, **kw}


def test_example_dates_and_the_window_counts_from_the_show_date(env, base, monkeypatch):
    # due 2026-12-15, shown 14 days before (2026-12-01); 2 months -> Upcoming from 2026-10-01
    r = env.bm.post("/api/reminders", mk("Plan the budget", "2026-12-15")).json()
    months(env.bm, 2)
    for day, view in ((dt.date(2026, 9, 30), "upcoming"), (dt.date(2026, 10, 1), "soon"), (dt.date(2026, 11, 30), "soon"),
                      (dt.date(2026, 12, 1), "due")):
        monkeypatch.setattr(_reminders, "today", lambda d=day: d)
        assert [v for v in ("due", "soon", "upcoming") if "Plan the budget" in titles(env.bm, v)] == [view], day
    monkeypatch.setattr(_reminders, "today", lambda: dt.date(2026, 10, 1))
    one = env.bm.get("/api/reminders?view=soon").json()[0]
    assert one["state"] == "SOON" and one["show_date"] == "2026-12-01" and one["can_edit"]
    assert r["id"] == one["id"]


def test_month_ends_clamp():
    rem = _reminders.Reminder(due_date=dt.date(2027, 3, 31), notify_days_before=0)
    assert not _reminders.is_soon(rem, 1, dt.date(2027, 2, 27))
    assert _reminders.is_soon(rem, 1, dt.date(2027, 2, 28))
    assert not _reminders.is_soon(rem, 0, dt.date(2027, 3, 30))


def test_zero_is_today(env, base):
    env.bm.post("/api/reminders", mk("Later", "2026-11-20"))
    assert titles(env.bm, "soon") == [] and titles(env.bm, "upcoming") == ["Later"]
    assert titles(env.ru, "soon") == [] and titles(env.ru, "upcoming") == []
    assert env.bm.get("/api/auth/me").json()["reminder_soon_months"] == 0
    assert env.bm.put("/api/me/preferences", {"reminder_soon_months": 13}).status_code == 422


def test_register_users_see_their_window_read_only_and_never_scheduled(env, base):
    env.bm.post("/api/reminders", mk("Soon", "2026-11-20"))          # shown 2026-11-06
    env.bm.post("/api/reminders", mk("Far", "2027-06-20"))           # shown 2027-06-06
    months(env.ru, 3)
    soon = env.ru.get("/api/reminders?view=soon").json()
    assert [i["title"] for i in soon] == ["Soon"]
    assert soon[0]["can_edit"] is False and soon[0]["can_resolve"] is False and soon[0]["can_edit_details"] is False
    assert titles(env.ru, "upcoming") == []
    assert env.ru.post(f"/api/reminders/{soon[0]['id']}/resolve", {}).status_code in (403, 409)
    assert env.ru.put(f"/api/reminders/{soon[0]['id']}", mk("x", "2026-11-20")).status_code == 403
    # each user's own window: the Budget Manager at 0 sees it under Scheduled
    assert titles(env.bm, "soon") == [] and titles(env.bm, "upcoming") == ["Soon", "Far"]


def test_budget_users_and_auditors(env, base, monkeypatch):
    env.bm.post("/api/reminders", mk("Soon", "2026-11-20"))
    for c in (env.bu, env.auditor):
        months(c, 12)
        assert titles(c, "soon") == [] and titles(c, "upcoming") == []    # never Upcoming or Scheduled
    r = env.bm.post("/api/reminders", mk("Now", "2026-10-01", days=0)).json()
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {"note": "Done"})
    for c in (env.bu, env.auditor):
        res = c.get("/api/reminders?view=resolved&range=all").json()   # today is pinned; #644's default is 3 months
        assert [i["title"] for i in res] == ["Now"] and res[0]["resolution_note"] == "Done"
        assert not res[0]["can_reopen"] and not res[0]["can_edit_details"] and not res[0]["can_attach"]
        assert c.post(f"/api/reminders/{r['id']}/reopen").status_code in (403, 404)
    p = env.ru.post("/api/reminders", {"scope": "PERSONAL", "title": "Mine", "due_date": "2026-10-01"}).json()
    env.ru.post(f"/api/reminders/{p['id']}/resolve", {})
    assert "Mine" not in titles(env.auditor, "resolved&range=all")              # personal stays private


def test_editing_follows_the_role_and_full_edit_until_due(env, base):
    r = env.bm.post("/api/reminders", mk("Soon", "2026-11-20")).json()
    months(env.bm, 2)
    u = env.bm.put(f"/api/reminders/{r['id']}", mk("Soon, renamed", "2026-11-27", repeat_every=1, repeat_unit="YEAR"))
    assert u.status_code == 200 and u.json()["state"] == "SOON"
    assert env.bm.delete(f"/api/reminders/{r['id']}").status_code in (200, 204)


def test_bell_and_dashboard_stay_due_only(env, base):
    env.bm.post("/api/reminders", mk("Soon", "2026-11-20"))
    months(env.bm, 12)
    assert env.bm.get("/api/reminders?view=due").json() == []
    counts = env.bm.get("/api/reminders/count")
    assert counts.status_code != 200 or counts.json().get("due", 0) == 0
