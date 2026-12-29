"""2.7.0 (#704): rejected budgets are hidden once the year is approved, left out of the Budget Review and not copied.
AC-BUD-REJ-001..006."""
import pytest


@pytest.fixture
def years(env):
    """FY2026 (approved): 51 Keep (01 Kid), 52 Raffle. FY2027 (Draft) copies both."""
    old = env.fy("2026", "2025-07-01", "2026-06-30")
    keep = env.budget(old["id"], "51", "Keep")
    kid = env.budget(old["id"], "01", "Kid", amount="200.00", parent=keep["id"])
    raf = env.budget(old["id"], "52", "Raffle", amount="700.00")
    env.approve(old["id"])
    new = env.fy("2027", "2026-07-01", "2027-06-30", copy_from_fiscal_year_id=old["id"], copy_budget_ids=[keep["id"], raf["id"]])
    return {"old": old, "new": new, "keep": keep, "kid": kid, "raf": raf}


def rows(env, fy, client=None):
    out = {}
    for r in (client or env.bm).get(f"/api/budgets?fiscal_year_id={fy['id']}").json()["expense"]:
        out.update({x["display_code"]: x for x in [r, *r["children"]]})
    return out


def reject(env, b, reason="Voted down"):
    r = env.bm.post(f"/api/budgets/{b['id']}/reject", {"reason": reason})
    assert r.status_code == 200, r.text


def review(env, fy, **q):
    r = env.bm.get("/api/reports/budget-review", params={"fiscal_year_id": fy["id"], "years": 5, "as_of": "2027-01-31", **q})
    assert r.status_code == 200, r.text
    return {(x["code"], bool(x.get("not_in_year"))): x for x in r.json()["expense"]}


def test_ac_bud_rej_001_hidden_once_approved(env, years):
    b = rows(env, years["new"])
    reject(env, b["52"])
    reject(env, b["51-01"])
    assert not any(x["hidden_rejected"] for x in rows(env, years["new"]).values())      # Draft: still deciding
    env.approve(years["new"]["id"])
    for client in (env.bm, env.auditor):
        b = rows(env, years["new"], client)
        assert {c for c, x in b.items() if x["hidden_rejected"]} == {"52", "51-01"}
        assert (b["52"]["requested_amount"], b["52"]["status_reason"]) == ("700.00", "Voted down")   # the record is kept


def test_ac_bud_rej_002_with_transactions_it_stays(env, years):
    leaf = {o["label"]: o["id"] for o in env.selectable(years["new"]["id"], "WITHDRAWAL")}["52 Raffle"]
    env.txn(env.account(opening="100.00")["id"], "WITHDRAWAL", [{"budget_id": leaf, "amount": "5.00"}])
    reject(env, rows(env, years["new"])["52"])
    env.approve(years["new"]["id"])
    assert rows(env, years["new"])["52"]["hidden_rejected"] is False
    assert review(env, years["new"])[("52", False)]["status"] == "REJECTED"


@pytest.mark.parametrize("approve", [False, True])
def test_ac_bud_rej_003_not_in_the_review_of_that_year(env, years, approve):
    b = rows(env, years["new"])
    reject(env, b["52"])
    reject(env, b["51-01"])
    never = env.budget(years["new"]["id"], "53", "Never valid")
    reject(env, never)
    if approve:
        env.approve(years["new"]["id"])
    r = review(env, years["new"])
    assert set(r) == {("51", False), ("51-00", False), ("51-01", True), ("52", True)}
    assert r[("52", True)]["not_in_year"] == {"fiscal_year": "FY2027", "last_year": "FY2026"}
    assert r[("52", True)]["history"][0]["budgeted"] == "700.00"


def test_ac_bud_rej_004_a_rejected_past_year_shows_no_figures(env, years):
    b = rows(env, years["new"])
    reject(env, b["52"])
    later = env.fy("2028", "2027-07-01", "2028-06-30")
    nxt = env.bm.post("/api/budgets", {"fiscal_year_id": later["id"], "code": "52", "name": "Raffle", "budget_type": "EXPENSE",
                                       "amount": "900.00", "continues_budget_id": b["52"]["id"]}).json()
    row = review(env, later)[("52", False)]
    assert row["id"] == nxt["id"]
    assert [h and h["budgeted"] for h in row["history"]] == ["700.00", None] and row["average"]["years"] == 1
    # the year after: the line is still found through its rejected year
    reject(env, nxt)
    assert review(env, later)[("52", True)]["not_in_year"]["last_year"] == "FY2026"


def test_entered_years_of_a_rejected_first_budget_are_kept(env):
    f = env.fy("2027", "2026-07-01", "2027-06-30")
    b = env.budget(f["id"], "52", "Raffle")
    assert env.bm.post(f"/api/budgets/{b['id']}/history/entered",
                       {"fiscal_year_label": "FY2025", "budgeted": "300.00", "actual": "250.00"}).status_code == 201
    reject(env, b)
    r = review(env, f)
    assert list(r) == [("52", True)] and r[("52", True)]["history"][0]["actual"] == "250.00"


def test_ac_bud_rej_005_not_copied_and_dropped_from_the_proposal(env, years):
    b = rows(env, years["new"])
    reject(env, b["52"])
    reject(env, b["51-01"])
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=years["new"]["id"],
                   copy_budget_ids=[b["51"]["id"], b["52"]["id"]])
    assert set(rows(env, later)) == {"51"}      # no sub-budget left: a simple budget
    e = env.bm.get("/api/reports/budget-proposal", params={"fiscal_year_id": years["new"]["id"], "format": "json"}).json()["expense"]
    assert [x["label"] for x in e["rows"]] == ["51 Keep"]
    assert [x["label"] for x in e["not_in_year"]] == ["51-01 Kid", "52 Raffle"]


def test_ac_bud_rej_006_deleted_in_a_draft_year(env, years):
    ba = env.user("budgetadmin", "FINANCIAL", ["BUDGET_MANAGER", "BUDGET_ADMIN"])
    raf = rows(env, years["new"])["52"]
    reject(env, raf)
    assert ba.post(f"/api/budgets/{raf['id']}/delete", {"reason": "Copied by mistake"}).status_code == 200
    assert "52" not in rows(env, years["new"])
