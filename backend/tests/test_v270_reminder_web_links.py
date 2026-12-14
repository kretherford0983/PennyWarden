"""2.7.0 (#625): web links in reminders. BR-REM-LINK-001 (typed addresses are shown as links - frontend, see the E2E
test) and BR-REM-LINK-002 (the Links list: http/https only, label, limits, server checks, copied to the next
occurrence, audited)."""
import datetime as dt

import pytest

from fmpoc.services import reminders as _reminders

TODAY = dt.date.today()
D = lambda n: (TODAY + dt.timedelta(days=n)).isoformat()  # noqa: E731
PORTAL = {"label": "State filing portal", "url": "https://filing.example.gov/annual?org=1"}


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def mk(c, **kw):
    return c.post("/api/reminders", {"scope": "ORGANIZATION", "title": "Annual filing", "due_date": D(5), **kw})


def test_links_saved_shown_and_kept_beside_the_item_link(env, base):
    r = mk(env.bm, web_links=[PORTAL, {"label": " Bank statements ", "url": "http://bank.example.com/s"}],
           link_type="BANK_ACCOUNT", link_id=base["acct"]["id"])
    assert r.status_code == 201, r.text
    r = r.json()
    assert r["web_links"] == [PORTAL, {"label": "Bank statements", "url": "http://bank.example.com/s"}]
    assert r["link"]["label"].startswith("Bank account")              # the item link is separate and kept
    # an edit that doesn't send web_links leaves them; an empty list clears them
    u = env.bm.put(f"/api/reminders/{r['id']}", {"scope": "ORGANIZATION", "title": "Annual filing", "due_date": D(6),
                                                 "link_type": "BANK_ACCOUNT", "link_id": base["acct"]["id"]}).json()
    assert u["web_links"] == r["web_links"] and u["link"] is not None
    assert env.bm.put(f"/api/reminders/{r['id']}", {"scope": "ORGANIZATION", "title": "Annual filing", "due_date": D(6),
                                                   "web_links": []}).json()["web_links"] == []
    ev = [e for e in env.auditor.get("/api/audit-events?object_type=reminder&sort=id&direction=asc").json()["items"]
          if e["action"] == "REMINDER_UPDATED"]
    assert ev[-1]["before"]["web_links"] and ev[-1]["after"]["web_links"] == []


@pytest.mark.parametrize("url", ["javascript:alert(1)", "JAVASCRIPT:alert(1)", "data:text/html,hi", "file:///etc/passwd",
                                 "mailto:a@example.org", "ftp://example.org", "https://", "example.org",
                                 "https://exa mple.org", "//example.org/x"])
def test_only_http_and_https_with_a_host(env, base, url):
    r = mk(env.bm, web_links=[{"label": "x", "url": url}])
    assert r.status_code == 422, url
    assert "https://" in r.text


def test_limits(env, base):
    assert mk(env.bm, web_links=[PORTAL] * 11).status_code == 422
    assert mk(env.bm, web_links=[PORTAL] * 10).status_code == 201
    assert mk(env.bm, web_links=[{"label": "x" * 81, "url": "https://e.org"}]).status_code == 422
    assert mk(env.bm, web_links=[{"label": "x", "url": "https://e.org/" + "a" * 2000}]).status_code == 422
    assert mk(env.bm, web_links=[{"label": " ", "url": "https://e.org"}]).status_code == 422


def test_copied_to_the_next_occurrence(env, base):
    r = mk(env.bm, due_date=D(0), repeat_every=1, repeat_unit="MONTH", web_links=[PORTAL]).json()
    env.bm.post(f"/api/reminders/{r['id']}/resolve", {})
    nxt = env.bm.get("/api/reminders?view=upcoming").json()
    assert len(nxt) == 1 and nxt[0]["web_links"] == [PORTAL]


def test_personal_reminder_links_stay_private(env, base):
    p = env.ru.post("/api/reminders", {"scope": "PERSONAL", "title": "Mine", "due_date": D(0), "web_links": [PORTAL]})
    assert p.status_code == 201 and p.json()["web_links"] == [PORTAL]
    assert all(i["title"] != "Mine" for i in env.bm.get("/api/reminders?view=due").json())
