"""2.7.0 (#628): attachments on a resolved reminder - optional, added when resolving or later by whoever may resolve
it, removed by marking (kept, audited), served only through the reminder, never in reports, not copied to the next
occurrence, kept when reopened. BR-REM-ATT-001."""
import datetime as dt

import pytest

from conftest import png_bytes, unique_pdf
from fmpoc.services import reminders as _reminders

TODAY = dt.date.today()
D = lambda n: (TODAY + dt.timedelta(days=n)).isoformat()  # noqa: E731


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def mk(c, **kw):
    r = c.post("/api/reminders", {"scope": "ORGANIZATION", "title": "File the 990", "due_date": D(0), **kw})
    assert r.status_code == 201, r.text
    return r.json()


def attach(client, rid, name="confirmation.pdf", data=None, ctype="application/pdf", anyway=False):
    return client.c.post(f"/api/reminders/{rid}/attachments{'?attach_anyway=true' if anyway else ''}",
                         files={"file": (name, data if data is not None else unique_pdf(), ctype)},
                         headers={"X-CSRF-Token": client.csrf})


def resolved(client, rid):
    return next(i for i in client.get("/api/reminders?view=resolved").json() if i["id"] == rid)


def test_attach_after_resolving_view_and_remove(env, base):
    r = mk(env.bm)
    assert attach(env.ru, r["id"]).status_code == 409                       # not yet resolved
    env.ru.post(f"/api/reminders/{r['id']}/resolve", {"note": "Filed"})
    pdf = unique_pdf()
    x = attach(env.ru, r["id"], data=pdf)
    assert x.status_code == 201, x.text
    att = x.json()["attachments"]
    assert [a["original_filename"] for a in att] == ["confirmation.pdf"] and x.json()["can_attach"]
    # the same file again asks first; a PNG later is fine
    dup = attach(env.ru, r["id"], data=pdf)
    assert dup.status_code == 409 and dup.json()["error"]["code"] == "DUPLICATE_ON_RECORD"
    assert attach(env.ru, r["id"], "photo.png", png_bytes(), "image/png").status_code == 201
    # bad files are refused like every attachment
    assert attach(env.ru, r["id"], "x.exe", b"MZ", "application/octet-stream").status_code == 415
    # served through the reminder; the generic attachment routes don't serve it
    url = att[0]["content_url"]
    got = env.bm.get(url)
    assert got.status_code == 200 and got.content == pdf and got.headers["x-content-type-options"] == "nosniff"
    assert env.bm.get(f"/api/attachments/{att[0]['id']}/content").status_code == 404
    assert env.bm.get(f"/api/attachments/{att[0]['id']}").status_code == 404
    # removing marks it removed (kept, audited)
    y = env.ru.post(f"/api/reminders/{r['id']}/attachments/{att[0]['id']}/remove")
    assert y.status_code == 200 and [a["original_filename"] for a in y.json()["attachments"]] == ["photo.png"]
    ev = [e["action"] for e in env.auditor.get("/api/audit-events?object_type=attachment").json()["items"]]
    assert "ATTACHMENT_ADDED" in ev and "ATTACHMENT_REMOVED" in ev


def test_who_may_add_and_see(env, base):
    r = mk(env.bm)
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    a = attach(env.bm, r["id"]).json()["attachments"][0]
    assert attach(env.auditor, r["id"]).status_code in (403, 404)           # can't resolve: can't attach
    assert env.ru.get(a["content_url"]).status_code == 200                   # Register Users see resolved reminders
    p = env.ru.post("/api/reminders", {"scope": "PERSONAL", "title": "Mine", "due_date": D(0)}).json()
    env.ru.post(f"/api/reminders/{p['id']}/resolve", {})
    pa = attach(env.ru, p["id"]).json()["attachments"][0]
    assert env.bm.get(pa["content_url"]).status_code == 404                  # another user's personal reminder
    assert attach(env.bm, p["id"]).status_code == 404


def test_kept_when_reopened_not_copied_to_the_next(env, base):
    r = mk(env.bm, repeat_every=1, repeat_unit="MONTH")
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    attach(env.bm, r["id"])
    nxt = env.bm.get("/api/reminders?view=upcoming").json()[0]
    assert nxt["attachments"] == [] and nxt["can_attach"] is False
    again = env.bm.post(f"/api/reminders/{r['id']}/reopen").json()
    assert len(again["attachments"]) == 1 and again["can_attach"] is False   # kept; added again once resolved
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    assert len(resolved(env.bm, r["id"])["attachments"]) == 1
