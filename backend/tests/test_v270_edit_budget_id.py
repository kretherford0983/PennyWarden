"""2.7.0 (#700): a Draft budget's ID can be changed. AC-BUD-ID-001..006."""
import datetime as dt

import pytest
from sqlalchemy import select

from fmpoc.models import AuditEvent


@pytest.fixture
def years(env):
    """FY2026 with Fundraiser 51 (sub-budgets 01, 02 and Other), copied into the Draft FY2027."""
    old = env.fy("2026", "2025-07-01", "2026-06-30")
    p = env.budget(old["id"], "51", "Fundraiser", amount="1000.00")
    env.budget(old["id"], "01", "Prizes", amount="300.00", parent=p["id"])
    env.budget(old["id"], "02", "Food", amount="200.00", parent=p["id"])
    r = env.bm.post("/api/fiscal-years", {"identifier": "2027", "start_date": "2026-07-01", "end_date": "2027-06-30",
                                          "copy_from_fiscal_year_id": old["id"], "copy_budget_ids": [p["id"]]})
    assert r.status_code == 201, r.text
    return old, r.json()


def rows(env, fy):
    return env.bm.get(f"/api/budgets?fiscal_year_id={fy['id']}").json()["expense"]


def codes(row):
    return [row["display_code"], *(k["display_code"] for k in row["children"])]


def patch(env, budget_id, **body):
    return env.bm.patch(f"/api/budgets/{budget_id}", body)


def leaf(env, fy, label):
    return {o["label"]: o["id"] for o in env.selectable(fy["id"], "WITHDRAWAL")}[label]


def test_ac_bud_id_001_parent_and_sub_budgets_follow(env, years):
    old, new = years
    before = rows(env, new)[0]
    assert codes(before) == ["51", "51-01", "51-02", "51-00"]
    assert patch(env, before["id"], code="50").status_code == 200
    after = rows(env, new)[0]
    assert codes(after) == ["50", "50-01", "50-02", "50-00"]
    assert after["continues_budget_id"] == before["continues_budget_id"] == rows(env, old)[0]["id"]
    assert [k["continues_budget_id"] for k in after["children"]] == [k["continues_budget_id"] for k in before["children"]]
    assert codes(rows(env, old)[0])[0] == "51"
    with env.app.state.session_factory() as db:
        ev = db.scalars(select(AuditEvent).where(AuditEvent.action == "BUDGET_UPDATED")).one()
        assert (ev.before_snapshot["parent_code"], ev.after_snapshot["parent_code"]) == ("51", "50")


def test_ac_bud_id_002_sub_budget_alone(env, years):
    new = years[1]
    kid = rows(env, new)[0]["children"][0]
    assert patch(env, kid["id"], code="09").status_code == 200
    assert codes(rows(env, new)[0]) == ["51", "51-02", "51-09", "51-00"]


def test_ac_bud_id_003_duplicate_and_reserved_are_refused(env, years):
    new = years[1]
    env.budget(new["id"], "60", "Office")
    p = next(r for r in rows(env, new) if r["code"] == "51")
    kid, other = p["children"][0], p["children"][-1]
    r = patch(env, p["id"], code="60", name="Changed")
    assert r.status_code == 409 and r.json()["error"]["code"] == "DUPLICATE_CODE"
    assert patch(env, p["id"], code="0").status_code == 422
    assert patch(env, kid["id"], code="02").status_code == 409
    assert patch(env, kid["id"], code="00").status_code == 422
    assert patch(env, other["id"], code="03").status_code == 422
    now = next(r for r in rows(env, new) if r["id"] == p["id"])
    assert now["name"] == "Fundraiser" and codes(now) == ["51", "51-01", "51-02", "51-00"]


def test_ac_bud_id_004_fixed_after_approval_even_unlocked(env, years):
    new = years[1]
    p = rows(env, new)[0]
    env.approve(new["id"])
    assert patch(env, p["id"], code="50").status_code == 409
    assert env.bm.post(f"/api/budgets/{p['id']}/unlock", {"reason": "Amend"}).status_code == 200
    r = patch(env, p["id"], code="50")
    assert r.status_code == 409 and r.json()["error"]["code"] == "BUDGET_ID_FIXED"
    assert patch(env, p["id"], code="51", name="Fundraisers").status_code == 200      # unchanged ID


def test_ac_bud_id_005_transactions_stay(env, years):
    new = years[1]
    acct = env.account(opening="1000.00", primary=True)["id"]
    env.txn(acct, "WITHDRAWAL", [{"budget_id": leaf(env, new, "51-01 Prizes"), "amount": "25.00"}], date="2026-08-01")
    assert patch(env, rows(env, new)[0]["id"], code="50").status_code == 200
    p = rows(env, new)[0]
    assert (p["actual"], p["children"][0]["actual"]) == ("25.00", "25.00")
    assert leaf(env, new, "50-01 Prizes")


def test_ac_bud_id_006_period_report_follows_continues(env, years, monkeypatch):
    import fmpoc.routers.reports as rep
    monkeypatch.setattr(rep, "_today", lambda: dt.date(2027, 1, 20))
    old, new = years
    env.budget(old["id"], "50", "Office")                    # unrelated: had the new ID last year
    acct = env.account(opening="1000.00", primary=True, opening_balance_date="2025-01-01")["id"]
    for label, amount in (("51-01 Prizes", "30.00"), ("51-00 Other", "5.00"), ("50 Office", "99.00")):
        env.txn(acct, "WITHDRAWAL", [{"budget_id": leaf(env, old, label), "amount": amount}], date="2025-10-10")
    assert patch(env, rows(env, new)[0]["id"], code="50").status_code == 200
    r = env.auditor.get("/api/reports/period", params={"fiscal_year_id": new["id"], "period": "Q2", "format": "json"})
    row = r.json()["budgets"]["expense"]["rows"][0]
    assert (row["code"], row["prior_period"]) == ("50", 3500)
    assert {k["code"]: k["prior_period"] for k in row["children"]} == {"50-01": 3000, "50-02": 0, "50-00": 500}
