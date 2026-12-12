"""2.7.0 (#627): Details, the item link and web links stay editable while a reminder is Due and after it's resolved;
the required fields and delete stay locked (CR-036). BR-REM-EDIT-001."""
import datetime as dt

import pytest

from fmpoc.services import reminders as _reminders

TODAY = dt.date.today()
D = lambda n: (TODAY + dt.timedelta(days=n)).isoformat()  # noqa: E731
LINK = {"label": "Portal", "url": "https://portal.example.org"}


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def mk(c, **kw):
    r = c.post("/api/reminders", {"scope": "ORGANIZATION", "title": "Insurance renewal", "due_date": D(0), **kw})
    assert r.status_code == 201, r.text
    return r.json()


def details(c, rid, **kw):
    return c.put(f"/api/reminders/{rid}/details", {"details": None, "link_type": None, "link_id": None, "web_links": [], **kw})


def test_due_reminder_details_link_and_web_links(env, base):
    r = mk(env.bm)
    assert r["state"] == "DUE" and r["can_edit_details"] and not r["can_edit"]
    # the full edit and delete stay locked (CR-036)
    assert env.bm.put(f"/api/reminders/{r['id']}", {"scope": "ORGANIZATION", "title": "x", "due_date": D(0)}).status_code == 409
    assert env.bm.delete(f"/api/reminders/{r['id']}").status_code == 409
    x = details(env.bm, r["id"], details="Call Pat at the agency", link_type="BANK_ACCOUNT", link_id=base["acct"]["id"],
                web_links=[LINK])
    assert x.status_code == 200, x.text
    x = x.json()
    assert (x["details"], x["web_links"], x["title"], x["due_date"]) == ("Call Pat at the agency", [LINK], "Insurance renewal", D(0))
    assert x["link"]["label"].startswith("Bank account") and x["state"] == "DUE"
    ev = [e for e in env.auditor.get("/api/audit-events?object_type=reminder&sort=id&direction=asc").json()["items"]
          if e["action"] == "REMINDER_UPDATED"]
    assert ev[-1]["after"]["edited_while"] == "DUE" and ev[-1]["before"]["details"] is None
    # the link is checked like in the full form
    assert details(env.bm, r["id"], link_type="BUDGET", link_id=None).status_code == 422
    assert details(env.bm, r["id"], web_links=[{"label": "x", "url": "javascript:alert(1)"}]).status_code == 422


def test_who_may_edit(env, base):
    r = mk(env.bm)
    assert details(env.ru, r["id"], details="x").status_code == 403         # Register Users resolve, they don't edit
    ru_view = next(i for i in env.ru.get("/api/reminders?view=due").json() if i["id"] == r["id"])
    assert ru_view["can_edit_details"] is False
    p = env.ru.post("/api/reminders", {"scope": "PERSONAL", "title": "Mine", "due_date": D(0)}).json()
    assert details(env.ru, p["id"], details="note to self").json()["details"] == "note to self"
    assert details(env.bm, p["id"], details="x").status_code == 404          # another user's personal reminder


def test_resolved_and_the_next_occurrence_isnt_changed(env, base):
    r = mk(env.bm, repeat_every=1, repeat_unit="YEAR", details="Old")
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {"note": "Renewed"})
    res = next(i for i in env.bm.get("/api/reminders?view=resolved").json() if i["id"] == r["id"])
    nxt = env.bm.get("/api/reminders?view=upcoming").json()[0]
    assert res["can_edit_details"] and res["next_occurrence"] == {"id": nxt["id"], "due_date": nxt["due_date"]}
    x = details(env.bm, r["id"], details="Agency moved: call the new office", web_links=[LINK]).json()
    assert x["state"] == "RESOLVED" and x["details"] == "Agency moved: call the new office"
    assert x["resolution_note"] == "Renewed" and x["next_occurrence"]["id"] == nxt["id"]
    after = env.bm.get("/api/reminders?view=upcoming").json()[0]
    assert after["details"] == "Old" and after["web_links"] == []             # not copied: updated by hand
    # Auditors see the resolved reminder but can't edit it
    assert details(env.auditor, r["id"], details="x").status_code in (403, 404)


def test_added_while_due_is_carried_to_the_next(env, base):
    r = mk(env.bm, repeat_every=1, repeat_unit="MONTH")
    details(env.bm, r["id"], details="Use form B-12", web_links=[LINK])
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    nxt = env.bm.get("/api/reminders?view=upcoming").json()[0]
    assert nxt["details"] == "Use form B-12" and nxt["web_links"] == [LINK]
