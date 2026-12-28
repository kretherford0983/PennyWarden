"""2.7.0 (#643): a Budget Manager assigns an organization reminder to one role (or Everyone). BR-REM-ROLE-001..005."""
import datetime as dt

import pytest

from fmpoc.services import reminders as _reminders

TODAY = dt.date.today()
D = lambda n: (TODAY + dt.timedelta(days=n)).isoformat()  # noqa: E731


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def mk(c, title, role=None, due=0, **kw):
    r = c.post("/api/reminders", {"scope": "ORGANIZATION", "title": title, "due_date": D(due), "assigned_role": role, **kw})
    assert r.status_code == 201, r.text
    return r.json()


def titles(c, view="due", who=None):
    return [i["title"] for i in c.get(f"/api/reminders?view={view}" + (f"&who={who}" if who else "")).json()]


def count(c):
    return c.get("/api/reminders/count").json()["due"]


def test_due_and_bell_follow_the_assignment(env, base):
    r = mk(env.bm, "Balance the account", "REGISTER_USER")
    mk(env.bm, "Board packet")                                           # Everyone
    assert r["assigned_role"] == "REGISTER_USER" and r["assigned_label"] == "Register Users"
    assert titles(env.ru) == ["Balance the account", "Board packet"] and count(env.ru) == 2
    assert titles(env.bm) == ["Board packet"] and count(env.bm) == 1   # not due "for them"
    assert titles(env.bu) == ["Board packet"] and titles(env.auditor) == ["Board packet"]
    # Budget Managers find the others to edit them (#627)
    assert titles(env.bm, who="others") == ["Balance the account"]
    assert sorted(titles(env.bm, who="all")) == ["Balance the account", "Board packet"]
    other = env.bm.get("/api/reminders?view=due&who=others").json()[0]
    assert other["mine"] is False and other["can_edit_details"] and not other["can_resolve"]
    assert env.bm.post(f"/api/reminders/{r['id']}/resolve", {}).status_code == 403
    x = env.bm.put(f"/api/reminders/{r['id']}/details", {"details": "Use the bank's PDF", "link_type": None,
                                                         "link_id": None, "web_links": []})
    assert x.status_code == 200
    # only Budget Managers can widen the list
    assert titles(env.ru, who="all") == titles(env.ru)


def test_auditors_and_budget_users_resolve_their_own(env, base):
    a = mk(env.bm, "Review Q4 statements", "AUDITOR", tasks=[{"title": "Bank statements"}])
    b = mk(env.bm, "Check the budget report", "BUDGET_USER")
    e = mk(env.bm, "Everyone's reminder")
    assert env.auditor.post(f"/api/reminders/{e['id']}/resolve", {}).status_code == 403   # not theirs to resolve
    assert env.ru.get(f"/api/reminders/{a['id']}").status_code in (404, 405) or a["title"] not in titles(env.ru)
    tid = a["tasks"][0]["id"]
    assert env.auditor.post(f"/api/reminders/{a['id']}/tasks/{tid}/tick", {}).status_code == 200
    assert env.auditor.post(f"/api/reminders/{a['id']}/resolve", {"note": "Reviewed"}).status_code == 200
    assert env.bu.post(f"/api/reminders/{b['id']}/resolve", {}).status_code == 200
    assert env.auditor.post(f"/api/reminders/{b['id']}/resolve", {}).status_code in (403, 404)


def test_who_sees_resolved(env, base):
    for title, role in (("For RU", "REGISTER_USER"), ("For BU", "BUDGET_USER"), ("For all", None)):
        r = mk(env.bm, title, role)
        who = {"REGISTER_USER": env.ru, "BUDGET_USER": env.bu, None: env.bm}[role]
        assert who.post(f"/api/reminders/{r['id']}/resolve", {}).status_code == 200
    q = "resolved&range=all"
    assert sorted(titles(env.auditor, q)) == ["For BU", "For RU", "For all"]         # oversight: every one
    assert sorted(titles(env.bu, q)) == ["For BU", "For all"]
    assert sorted(titles(env.ru, q)) == ["For RU", "For all"]
    assert titles(env.bm, q) == ["For all"] and sorted(titles(env.bm, q, "all")) == ["For BU", "For RU", "For all"]


def test_set_while_scheduled_copied_to_the_next_and_personal_ignored(env, base):
    r = mk(env.bm, "Weekly balance", "REGISTER_USER", due=0, repeat_every=1, repeat_unit="WEEK")
    env.ru.post(f"/api/reminders/{r['id']}/resolve", {})
    nxt = env.bm.get("/api/reminders?view=upcoming").json()[0]
    assert nxt["assigned_role"] == "REGISTER_USER"
    u = env.bm.put(f"/api/reminders/{nxt['id']}", {"scope": "ORGANIZATION", "title": "Weekly balance", "due_date": nxt["due_date"],
                                                   "assigned_role": "AUDITOR"})
    assert u.status_code == 200 and u.json()["assigned_role"] == "AUDITOR"
    p = env.ru.post("/api/reminders", {"scope": "PERSONAL", "title": "Mine", "due_date": D(0), "assigned_role": "AUDITOR"})
    assert p.status_code == 201 and p.json()["assigned_role"] is None
    assert env.bm.post("/api/reminders", {"scope": "ORGANIZATION", "title": "x", "due_date": D(1),
                                          "assigned_role": "ADMINISTRATOR"}).status_code == 422
    ev = [e for e in env.auditor.get("/api/audit-events?object_type=reminder&sort=id&direction=asc").json()["items"]
          if e["action"] == "REMINDER_UPDATED"]
    assert ev[-1]["before"]["assigned_role"] == "REGISTER_USER" and ev[-1]["after"]["assigned_role"] == "AUDITOR"


def test_register_users_upcoming_window_follows_it(env, base):
    mk(env.bm, "Soon, for BU", "BUDGET_USER", due=20)
    mk(env.bm, "Soon, for RU", "REGISTER_USER", due=20)
    env.ru.put("/api/me/preferences", {"reminder_soon_months": 2})
    assert titles(env.ru, "soon") == ["Soon, for RU"]
