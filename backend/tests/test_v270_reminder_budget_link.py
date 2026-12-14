"""2.7.0 (#626): a repeating reminder's budget or Fiscal Year link follows into the Fiscal Year of each occurrence's
due date, through Historic Budget Traceability (#89). BR-REM-REPEAT-LINK-001/002."""
import datetime as dt

import pytest

from fmpoc.services import reminders as _reminders

TODAY = dt.date(2027, 6, 1)          # inside the base FY2027 (2026-07-01 - 2027-06-30)


@pytest.fixture(autouse=True)
def _pinned_today(monkeypatch):
    monkeypatch.setattr(_reminders, "today", lambda: TODAY)


def mk(env, link_type, link_id, every=1, **kw):
    r = env.bm.post("/api/reminders", {"scope": "ORGANIZATION", "title": "Plan next budget", "due_date": "2027-06-15",
                                       "notify_days_before": 30, "repeat_every": every, "repeat_unit": "YEAR",
                                       "link_type": link_type, "link_id": link_id, **kw})
    assert r.status_code == 201, r.text
    return r.json()


def resolve_next(env, r):
    assert env.bm.post(f"/api/reminders/{r['id']}/resolve", {}).status_code == 200
    nxt = [i for i in env.bm.get("/api/reminders?view=upcoming").json() if i["title"] == r["title"]]
    assert len(nxt) == 1
    return nxt[0]


def one(env, rid):
    return next(i for v in ("upcoming", "due") for i in env.bm.get(f"/api/reminders?view={v}").json() if i["id"] == rid)


def fy28(env, **kw):
    return env.fy("2028", "2027-07-01", "2028-06-30", **kw)


def audits(env, rid):
    return [e for e in env.auditor.get("/api/audit-events?object_type=reminder&sort=id&direction=asc").json()["items"]
            if int(e["object_id"]) == rid]


def test_next_occurrence_links_to_the_copied_budget(env, base):
    fy28(env, copy_from_fiscal_year_id=base["fy"]["id"], copy_budget_ids=[base["exp"]["id"]])
    r = mk(env, "BUDGET", base["exp"]["id"])
    n = resolve_next(env, r)
    assert n["due_date"] == "2028-06-15" and n["link"]["id"] != base["exp"]["id"]
    assert n["link"]["label"] == "Budget 1000 Operations (FY2028)" and n["link_notice"] is None
    assert audits(env, n["id"])[0]["after"]["link_id"] == n["link"]["id"]   # created with the new link
    # the reminder that was resolved keeps its own year's budget
    assert r["link"]["id"] == base["exp"]["id"]


def test_year_not_created_yet_then_created_by_copy(env, base):
    n = resolve_next(env, mk(env, "BUDGET", base["exp"]["id"]))
    assert n["link"]["id"] == base["exp"]["id"]
    assert n["link_notice"]["level"] == "info" and "No Fiscal Year covers 2028-06-15 yet" in n["link_notice"]["text"]
    fy28(env, copy_from_fiscal_year_id=base["fy"]["id"], copy_budget_ids=[base["exp"]["id"]])
    m = one(env, n["id"])
    assert m["link"]["id"] != base["exp"]["id"] and "FY2028" in m["link"]["label"] and m["link_notice"] is None
    upd = [e for e in audits(env, n["id"]) if e["action"] == "REMINDER_UPDATED"]
    assert len(upd) == 1 and upd[0]["before"]["link_id"] == base["exp"]["id"] and upd[0]["after"]["link_followed"]


def test_warning_until_a_budget_continues_it(env, base):
    f = fy28(env)                                     # created empty: nothing continues 1000 Operations
    n = resolve_next(env, mk(env, "BUDGET", base["exp"]["id"]))
    assert n["link"]["id"] == base["exp"]["id"] and n["link_notice"]["level"] == "warning"
    assert n["link_notice"]["text"].startswith("No FY2028 budget continues ") and "(FY2027)" in n["link_notice"]["text"]
    # a renamed budget that continues it: the link follows
    b = env.bm.post("/api/budgets", {"fiscal_year_id": f["id"], "code": "1200", "name": "Upkeep", "budget_type": "EXPENSE",
                                     "amount": "10.00", "continues_budget_id": base["exp"]["id"]})
    assert b.status_code == 201, b.text
    m = one(env, n["id"])
    assert m["link"]["id"] == b.json()["id"] and "1200 Upkeep" in m["link"]["label"] and m["link_notice"] is None


def test_fiscal_year_link_and_skipped_years(env, base):
    n = resolve_next(env, mk(env, "FISCAL_YEAR", base["fy"]["id"]))
    assert n["link_notice"]["level"] == "info"
    f = fy28(env)
    assert one(env, n["id"])["link"]["id"] == f["id"]
    # every 2 years: FY2027 -> (FY2028) -> FY2029, followed step by step
    r = mk(env, "BUDGET", base["exp"]["id"], every=2, title="Audit")
    f28b = env.bm.post("/api/budgets", {"fiscal_year_id": f["id"], "code": "1000", "name": "Operations",
                                        "budget_type": "EXPENSE", "amount": "1.00",
                                        "continues_budget_id": base["exp"]["id"]}).json()
    f29 = env.fy("2029", "2028-07-01", "2029-06-30", copy_from_fiscal_year_id=f["id"], copy_budget_ids=[f28b["id"]])
    n2 = resolve_next(env, r)
    assert n2["due_date"] == "2029-06-15" and "FY2029" in n2["link"]["label"] and n2["link_notice"] is None
    assert f29["display_name"] == "FY2029"


def test_one_time_and_first_reminders_are_unchanged(env, base):
    fy28(env, copy_from_fiscal_year_id=base["fy"]["id"], copy_budget_ids=[base["exp"]["id"]])
    once = env.bm.post("/api/reminders", {"scope": "ORGANIZATION", "title": "Once", "due_date": "2028-01-15",
                                          "link_type": "BUDGET", "link_id": base["exp"]["id"]}).json()
    assert once["link"]["id"] == base["exp"]["id"] and once["link_notice"] is None
    first = env.bm.post("/api/reminders", {"scope": "ORGANIZATION", "title": "First", "due_date": "2028-01-15",
                                           "repeat_every": 1, "repeat_unit": "YEAR", "link_type": "BUDGET",
                                           "link_id": base["exp"]["id"]}).json()
    assert first["link"]["id"] == base["exp"]["id"] and first["link_notice"] is None
