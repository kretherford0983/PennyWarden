"""2.7.0 (#702): a standalone Draft budget moves under another budget and its earlier years follow it.
AC-BUD-MOVE-001..006."""
import pytest
from sqlalchemy import select

from fmpoc.models import AuditEvent, Reminder


@pytest.fixture
def years(env):
    """FY2026 (approved): 51 Fundraisers, 53 Trap Shoot, each with FY2025 entered. FY2027 (Draft) copies both."""
    old = env.fy("2026", "2025-07-01", "2026-06-30")
    fr = env.budget(old["id"], "51", "Fundraisers", amount="4500.00")
    trap = env.budget(old["id"], "53", "Trap Shoot", amount="800.00")
    for b, budgeted, actual in ((fr, "4000.00", "5434.02"), (trap, "750.00", "872.54")):
        r = env.bm.post(f"/api/budgets/{b['id']}/history/entered",
                        {"fiscal_year_label": "FY2025", "budgeted": budgeted, "actual": actual})
        assert r.status_code == 201, r.text
    env.approve(old["id"])
    acct = env.account(opening="9000.00")
    for label, amount in (("51 Fundraisers", "100.00"), ("53 Trap Shoot", "30.00")):
        env.txn(acct["id"], "WITHDRAWAL", [{"budget_id": leaf(env, old, label), "amount": amount}], date="2026-03-01")
    new = env.fy("2027", "2026-07-01", "2027-06-30", copy_from_fiscal_year_id=old["id"], copy_budget_ids=[fr["id"], trap["id"]])
    b = rows(env, new)
    return {"old": old, "new": new, "fr26": fr, "trap26": trap, "fr": b["51"], "trap": b["53"], "acct": acct}


def leaf(env, fy, label):
    return {o["label"]: o["id"] for o in env.selectable(fy["id"], "WITHDRAWAL")}[label]


def tree(env, fy):
    return env.bm.get(f"/api/budgets?fiscal_year_id={fy['id']}").json()


def rows(env, fy):
    return {x["display_code"]: x for r in tree(env, fy)["expense"] + tree(env, fy)["income"] for x in [r, *r["children"]]}


def move(env, b, parent, code="03", client=None):
    return (client or env.bm).post(f"/api/budgets/{b['id']}/move", {"parent_budget_id": parent["id"], "code": code})


def review(env, fy, **q):
    r = env.bm.get("/api/reports/budget-review", params={"fiscal_year_id": fy["id"], "years": 5, "as_of": "2027-01-31", **q})
    assert r.status_code == 200, r.text
    return r.json()["expense"] if q.get("format", "json") == "json" else r


def cell(c):
    return c and (c["budgeted"], c["actual"], c["entered_as"])


def test_ac_bud_move_001_amounts_and_audit(env, years):
    total = tree(env, years["new"])["expense_summary"]["amount"]
    r = move(env, years["trap"], years["fr"])
    assert r.status_code == 200, r.text
    b = rows(env, years["new"])
    assert {c: x["amount"] for c, x in b.items()} == {"51": "5300.00", "51-03": "800.00", "51-00": "4500.00"}
    assert b["51-03"]["id"] == years["trap"]["id"]
    assert tree(env, years["new"])["expense_summary"]["amount"] == total
    with env.app.state.session_factory() as db:
        ev = db.scalars(select(AuditEvent).where(AuditEvent.action == "BUDGET_MOVED")).one()
    assert ev.before_snapshot["budget"]["parent_code"] == "53" and ev.after_snapshot["budget"]["child_code"] == "03"
    assert (ev.before_snapshot["parent"]["amount"], ev.after_snapshot["parent"]["amount"]) == ("4500.00", "5300.00")
    env.approve(years["new"]["id"])
    assert set(rows(env, years["new"])) == {"51", "51-03", "51-00"}


def test_ac_bud_move_002_everything_follows(env, years):
    env.admin.put("/api/system/modules", {"fundraisers": True})
    ev = env.bm.post("/api/fundraisers", {"name": "Shoot", "event_type": "EVENT", "start_date": "2027-01-16",
                                          "budget_ids": [years["trap"]["id"]]}).json()
    own = leaf(env, years["new"], "53 Trap Shoot")
    t = env.txn(years["acct"]["id"], "WITHDRAWAL", [{"budget_id": own, "amount": "12.00"}], date="2026-09-01")
    on_parent = env.txn(years["acct"]["id"], "WITHDRAWAL",
                        [{"budget_id": leaf(env, years["new"], "51 Fundraisers"), "amount": "7.00"}], date="2026-09-01")
    with env.app.state.session_factory() as db:
        import datetime as dt
        db.add(Reminder(workspace_id=1, scope="ORGANIZATION", owner_user_id=1, title="Order clays", due_date=dt.date(2027, 1, 2), link_type="BUDGET", link_id=own))
        db.commit()
    assert move(env, years["trap"], years["fr"]).status_code == 200
    b = rows(env, years["new"])
    assert (b["51-03"]["actual"], b["51-00"]["actual"], b["51"]["actual"]) == ("12.00", "7.00", "19.00")
    a = env.ru.get(f"/api/transactions/{t['id']}").json()["allocations"][0]
    assert a["budget"]["id"] == years["trap"]["id"]
    assert env.ru.get(f"/api/transactions/{on_parent['id']}").json()["allocations"][0]["budget"]["id"] == b["51-00"]["id"]
    assert [x["id"] for x in env.bm.get(f"/api/fundraisers/{ev['id']}").json()["budgets"]] == [years["trap"]["id"]]
    with env.app.state.session_factory() as db:
        assert db.scalars(select(Reminder).where(Reminder.title == "Order clays")).one().link_id == years["trap"]["id"]
    h = env.bm.get(f"/api/budgets/{years['trap']['id']}/history").json()
    assert [(x["code"], x["amount"], x["actual"]) for x in h] == [("53", "800.00", "30.00"), ("51-03", "800.00", "12.00")]
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=years["new"]["id"], copy_budget_ids=[years["fr"]["id"]])
    assert rows(env, later)["51-03"]["continues_budget_id"] == years["trap"]["id"]


def test_ac_bud_move_003_refused(env, years):
    new = years["new"]
    kid = env.budget(new["id"], "01", "Kid", amount="1.00", parent=years["fr"]["id"])
    inc = env.budget(new["id"], "100", "Gifts", "INCOME")
    rej = env.budget(new["id"], "60", "Rejected")
    env.bm.post(f"/api/budgets/{rej['id']}/reject", {"reason": "no"})
    before = rows(env, new)
    other_year = env.fy("2028", "2027-07-01", "2028-06-30")
    far = env.budget(other_year["id"], "51", "Fundraisers")
    trap, fr = years["trap"], years["fr"]
    for b, p, code, want in ((trap, fr, "01", "DUPLICATE_CODE"), (trap, fr, "00", "VALIDATION_ERROR"),
                             (trap, inc, "03", "VALIDATION_ERROR"), (trap, trap, "03", "VALIDATION_ERROR"),
                             (trap, kid, "03", "VALIDATION_ERROR"), (trap, far, "03", "VALIDATION_ERROR"),
                             (trap, rej, "03", "PARENT_NOT_ACTIVE"), (fr, trap, "03", "HAS_SUB_BUDGETS"),
                             (kid, trap, "03", "VALIDATION_ERROR"), (rej, fr, "03", "BUDGET_NOT_DRAFT"),
                             (before["51-00"], trap, "03", "SYSTEM_MANAGED"),
                             (years["trap26"], years["fr26"], "03", "BUDGET_NOT_DRAFT")):
        r = move(env, b, p, code)
        assert r.status_code in (409, 422) and r.json()["error"]["code"] == want, (code, want, r.text)
    assert move(env, trap, fr, client=env.ru).status_code == 403
    assert rows(env, new) == before
    env.approve(new["id"])
    env.bm.post(f"/api/budgets/{trap['id']}/unlock", {"reason": "x"})
    assert move(env, trap, fr).json()["error"]["code"] == "BUDGET_NOT_DRAFT"


def test_invoiced_income_must_match(env, years):
    a = env.budget(years["new"]["id"], "100", "Sales", "INCOME")
    b = env.budget(years["new"]["id"], "101", "Shirts", "INCOME")
    assert env.bm.put(f"/api/budgets/{a['id']}/invoiced-income", {"invoiced_income": True}).status_code == 200
    assert move(env, b, a).json()["error"]["code"] == "INVOICED_INCOME_DIFFERS"
    env.bm.put(f"/api/budgets/{b['id']}/invoiced-income", {"invoiced_income": True})
    assert move(env, b, a).status_code == 200


def _check_review(env, years):
    got = review(env, years["new"])
    assert [(x["code"], bool(x.get("not_in_year"))) for x in got] == [("51", False), ("51-00", False), ("51-03", False)]
    parent, other, trap = got
    assert parent["history"] == [None, None] and parent["average"] is None and parent["history_notes"] == [None, None]
    assert [cell(c) for c in other["history"]] == [("4000.00", "5434.02", "51 Fundraisers"), ("4500.00", "100.00", "51 Fundraisers")]
    assert [cell(c) for c in trap["history"]] == [("750.00", "872.54", "53 Trap Shoot"), ("800.00", "30.00", "53 Trap Shoot")]


def test_ac_bud_move_004_by_hand_gives_the_same_report(env, years):
    """As Kyle did it on dev: a new sub-budget, the old one deleted, an included-in mark left behind."""
    new, trap26 = years["new"], years["trap26"]
    ba = env.user("budgetadmin", "FINANCIAL", ["BUDGET_MANAGER", "BUDGET_ADMIN"])
    env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"amount": "5300.00"})
    kid = env.budget(new["id"], "03", "Trap Shoot", amount="800.00", parent=years["fr"]["id"])
    assert env.bm.post(f"/api/budgets/{kid['id']}/history/inclusions",
                       {"fiscal_year_id": years["old"]["id"], "included_budget_id": trap26["id"]}).status_code == 201
    assert ba.post(f"/api/budgets/{years['trap']['id']}/delete", {"reason": "moved"}).status_code == 200
    opts = env.bm.get("/api/budgets/continue-options", params={"fiscal_year_id": new["id"], "budget_type": "EXPENSE",
                                                               "level": "sub-budget", "budget_id": kid["id"]}).json()
    assert [o["label"] for g in opts for o in g["options"]] == ["FY2026 - 53 - Trap Shoot"]
    assert env.bm.patch(f"/api/budgets/{kid['id']}", {"continues_budget_id": trap26["id"]}).status_code == 200
    _check_review(env, years)


def test_a_sub_budget_cannot_continue_a_roll_up_nor_a_budget_a_sub_budget(env):
    f = env.fy("2026", "2025-07-01", "2026-06-30")
    top = env.budget(f["id"], "51", "Top")
    sub = env.budget(f["id"], "01", "Sub", amount="1.00", parent=top["id"])
    g = env.fy("2027", "2026-07-01", "2027-06-30")
    p = env.budget(g["id"], "51", "Top")
    k = env.budget(g["id"], "01", "Sub", amount="1.00", parent=p["id"])
    assert env.bm.patch(f"/api/budgets/{k['id']}", {"continues_budget_id": top["id"]}).status_code == 422
    assert env.bm.patch(f"/api/budgets/{p['id']}", {"continues_budget_id": sub["id"]}).status_code == 422


def test_ac_bud_move_005_review_and_outputs(env, years):
    assert move(env, years["trap"], years["fr"]).status_code == 200
    _check_review(env, years)
    assert "as 53 Trap Shoot" in review(env, years["new"], format="csv").text
    assert review(env, years["new"], format="pdf").headers["content-type"] == "application/pdf"
    assert review(env, years["new"], projected=True, include_next=True)[1]["code"] == "51-00"
    e = env.bm.get("/api/reports/budget-proposal", params={"fiscal_year_id": years["new"]["id"], "format": "json"}).json()["expense"]
    assert e["not_in_year"] == [] and [k["previous_budget"] for k in e["rows"][0]["children"]] == ["4500.00", "800.00"]


def test_new_sub_budget_marked_or_not(env, years):
    kid = env.budget(years["new"]["id"], "05", "Kiwanis", amount="10.00", parent=years["fr"]["id"])
    assert env.bm.post(f"/api/budgets/{kid['id']}/history/inclusions",
                       {"fiscal_year_id": years["old"]["id"], "included_budget_id": years["fr26"]["id"]}).status_code == 201
    row = next(x for x in review(env, years["new"]) if x["code"] == "51-05")
    assert row["history_notes"] == ["history on Other", "included in 51-00 Other"]


def test_other_shows_its_history_when_it_is_zero(env, years):
    env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"amount": "0.00"})
    assert move(env, years["trap"], years["fr"]).status_code == 200
    assert "51-00" not in rows(env, years["new"])
    got = review(env, years["new"], projected=True)
    assert [x["code"] for x in got] == ["51", "51-00", "51-03"] and got[1]["choosable"] is False


def test_ac_bud_move_006_other_goes_back_down(env, years):
    assert move(env, years["trap"], years["fr"]).status_code == 200
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=years["new"]["id"], copy_budget_ids=[years["fr"]["id"]])
    codes = lambda n: [x["code"] for x in review(env, later, years=n)]      # noqa: E731
    assert codes(1) == ["51", "51-03", "51-00"]                             # FY2027 only: the parent has its own amounts
    assert codes(2) == ["51", "51-00", "51-03"]                             # FY2026 shown too
    parent = review(env, later, years=2)[0]
    assert parent["history"][0] is None and parent["history"][1]["budgeted"] == "5300.00"


def test_invoice_products_and_next_year_follow(env, base):
    """What points at a standalone budget's own Other (an invoice product) follows the move, also into the next year."""
    from fmpoc.models import Budget, FiscalYear
    from fmpoc.services.invoice_catalog import budget_for_year
    from fmpoc.services.reminders import _budget_in
    env.admin.put("/api/system/modules", {"invoices": True})
    im = env.user("invmgr", "FINANCIAL", ["INVOICE_MANAGER"])
    sales = env.budget(base["fy"]["id"], "100", "Sales", "INCOME")
    for b in (sales, base["inc"]):
        assert env.bm.put(f"/api/budgets/{b['id']}/invoiced-income", {"invoiced_income": True}).status_code == 200
    unit = im.get("/api/invoices/catalog/unit-types").json()[0]["id"]
    body = {"name": "Dues", "unit_price": "1.00", "unit_type_id": unit, "budget_id": base["inc_leaf"]}
    p = im.post("/api/invoices/catalog/products", body)
    assert p.status_code == 201, p.text
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=base["fy"]["id"],
                   copy_budget_ids=[base["inc"]["id"], sales["id"]])
    nxt = {x["name"]: x for x in tree(env, later)["income"]}
    moved = nxt["Donations"]
    assert move(env, moved, nxt["Sales"], "01").status_code == 200
    with env.app.state.session_factory() as db:                 # from last year's Other to the moved budget
        fy, own = db.get(FiscalYear, later["id"]), db.get(Budget, base["inc_leaf"])
        assert budget_for_year(db, own.id, fy).id == moved["id"]
        assert _budget_in(db, own, fy) == (db.get(Budget, moved["id"]), True)
    assert move(env, base["inc"], sales, "01").status_code == 200       # and in the same year
    now = next(x for x in im.get("/api/invoices/catalog/products").json() if x["id"] == p.json()["id"])
    assert now["budget"]["id"] == base["inc"]["id"] and now["needs_budget"] is False


def test_included_in_uses_the_names_of_the_reported_year(env, years):
    """Kyle, 2026-12-29: after 51 became 50, "included in 51 Fundraisers" named a budget that isn't on the report."""
    new, old = years["new"], years["old"]
    a = env.budget(new["id"], "01", "Steak Fry", amount="10.00", parent=years["fr"]["id"])
    b = env.budget(new["id"], "02", "Golf", amount="10.00", parent=years["fr"]["id"])
    c = env.budget(new["id"], "80", "Raffle", amount="10.00")
    gone = env.budget(new["id"], "81", "Bingo", amount="10.00")
    for x, target in ((a, years["fr26"]), (b, years["trap26"]), (c, years["fr26"]), (gone, years["trap26"])):
        assert env.bm.post(f"/api/budgets/{x['id']}/history/inclusions",
                           {"fiscal_year_id": old["id"], "included_budget_id": target["id"]}).status_code == 201
    assert env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"code": "50"}).status_code == 200
    assert move(env, years["trap"], years["fr"]).status_code == 200
    note = lambda code: next(x for x in review(env, new) if x["code"] == code)["history_notes"][1]      # noqa: E731
    assert note("50-01") == note("80") == "included in 50-00 Other"
    assert note("50-02") == note("81") == "included in 50-03 Trap Shoot"
    # without a budget in the reported year it is on the report under its old name ("not in FY2027")
    assert env.bm.patch(f"/api/budgets/{years['trap']['id']}", {"continues_budget_id": None}).status_code == 200
    assert note("50-02") == "included in 53 Trap Shoot"
    assert "53" in {x["code"] for x in review(env, new) if x.get("not_in_year")}
    # the budget's own History keeps the name it had that year
    h = env.bm.get(f"/api/budgets/{a['id']}/history/entered").json()["inclusions"][0]
    assert h["included_in"] == "51 Fundraisers"


def test_history_of_other_shows_its_earlier_years(env, years):
    """Kyle, 2026-12-29: the History window of Other matches the Budget Review."""
    new, old = years["new"], years["old"]
    hist = lambda b: [(x["fiscal_year"]["display_name"], x["code"], x["name"], x["amount"], x["actual"], x["this"])     # noqa: E731
                      for x in env.bm.get(f"/api/budgets/{b['id']}/history").json()]
    entered = lambda b: env.bm.get(f"/api/budgets/{b['id']}/history/entered").json()     # noqa: E731
    assert move(env, years["trap"], years["fr"]).status_code == 200
    other = rows(env, new)["51-00"]
    assert other["has_history"] is True
    assert hist(other) == [("FY2026", "51", "Fundraisers", "4500.00", "100.00", False),
                           ("FY2027", "51-00", "Other", "4500.00", "0.00", True)]
    v = entered(other)
    assert [(e["fiscal_year_label"], e["code_shown"], e["budgeted"], e["actual"]) for e in v["entries"]] == [("FY2025", "51", "4000.00", "5434.02")]
    assert v["follows"]["id"] == years["fr"]["id"] and v["can_enter"] is False
    # a mark made before the link (as when rebuilding by hand) is not counted: that year has figures
    link = lambda to: env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"continues_budget_id": to}).status_code     # noqa: E731
    assert link(None) == 200
    m = env.bm.post(f"/api/budgets/{other['id']}/history/inclusions", {"fiscal_year_id": old["id"], "included_budget_id": years["fr26"]["id"]})
    assert m.status_code == 201, m.text
    assert link(years["fr26"]["id"]) == 200
    assert [m["counted"] for m in entered(other)["inclusions"]] == [False]
    # the main budget keeps its own History; a year later Other's line goes through this year's Other
    assert [h[1] for h in hist(years["fr"])] == ["51", "51"] and entered(years["fr"])["follows"] is None
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=new["id"], copy_budget_ids=[years["fr"]["id"]])
    assert [h[1] for h in hist(rows(env, later)["51-00"])] == ["51", "51-00", "51-00"]
    assert [h[1] for h in hist(rows(env, later)["51-03"])] == ["53", "51-03", "51-03"]


def test_history_of_other_without_a_link_is_its_own(env, years):
    env.budget(years["new"]["id"], "01", "Kid", amount="1.00", parent=years["fr"]["id"])
    assert env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"continues_budget_id": None}).status_code == 200
    other = rows(env, years["new"])["51-00"]
    h = env.bm.get(f"/api/budgets/{other['id']}/history").json()
    v = env.bm.get(f"/api/budgets/{other['id']}/history/entered").json()
    assert [x["code"] for x in h] == ["51-00"] and v["entries"] == [] and v["follows"] is None and v["can_enter"] is True


def _proposal(env, fy):
    r = env.bm.get("/api/reports/budget-proposal", params={"fiscal_year_id": fy["id"], "format": "json"})
    assert r.status_code == 200, r.text
    return r.json()["expense"]


def test_proposal_puts_last_year_on_other(env, years):
    """Kyle, 2026-12-29: Fundraisers must not look like an increase because Trap Shoot moved in."""
    before = _proposal(env, years["new"])["total"]
    assert move(env, years["trap"], years["fr"]).status_code == 200
    e = _proposal(env, years["new"])
    row = e["rows"][0]
    got = [(x["label"], x.get("previous_as"), x["previous_budget"], x["proposed"], x["change"]) for x in [row, *row["children"]]]
    assert got == [("51 Fundraisers", None, "—", "5300.00", "—"),
                   ("51-00 Other", "51 Fundraisers", "4500.00", "4500.00", "0.00"),
                   ("51-03 Trap Shoot", "53 Trap Shoot", "800.00", "800.00", "0.00")]
    assert e["total"] == before and e["not_in_year"] == []
    q = {"fiscal_year_id": years["new"]["id"]}
    import io

    from pptx import Presentation
    from pypdf import PdfReader
    pdf = env.bm.get("/api/reports/budget-proposal", params=q)
    text = " ".join(" ".join(p.extract_text() for p in PdfReader(io.BytesIO(pdf.content)).pages).split())
    deck = Presentation(io.BytesIO(env.bm.get("/api/reports/budget-proposal", params={**q, "format": "pptx"}).content))
    cells = " ".join(c.text for s in deck.slides for sh in s.shapes if getattr(sh, "has_table", False) and sh.has_table
                     for r in sh.table.rows for c in r.cells)
    for out in (text, " ".join(cells.split())):
        assert "51-00 Other (as 51 Fundraisers) $4,500.00" in out and "51-03 Trap Shoot (as 53 Trap Shoot) $800.00" in out
    # when Other has nothing this year, last year's amounts still show on it
    assert env.bm.patch(f"/api/budgets/{years['fr']['id']}", {"amount": "800.00"}).status_code == 200
    kids = _proposal(env, years["new"])["rows"][0]["children"]
    assert [(k["label"], k["previous_budget"], k["proposed"]) for k in kids][0] == ("51-00 Other", "4500.00", "0.00")


def test_proposal_the_year_after_is_back_to_normal(env, years):
    assert move(env, years["trap"], years["fr"]).status_code == 200
    later = env.fy("2028", "2027-07-01", "2028-06-30", copy_from_fiscal_year_id=years["new"]["id"], copy_budget_ids=[years["fr"]["id"]])
    row = _proposal(env, later)["rows"][0]
    assert row["previous_budget"] == "5300.00" and [k["label"] for k in row["children"]] == ["51-03 Trap Shoot", "51-00 Other"]
    assert all(k["previous_as"] is None for k in row["children"])
