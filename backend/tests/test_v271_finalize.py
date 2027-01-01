"""2.7.1 (#729): Finalize for Reporting (BR-FY-FINAL-001..007). The year used here, calendar 2024, has always ended; its
"today" is only replaced where a test needs the year to be running."""
import datetime as dt
import io

import pytest
from pptx import Presentation
from pypdf import PdfReader


@pytest.fixture
def y(env):
    """Approved FY2024 with a checking account, a savings account without a register and three transactions."""
    fy = env.fy("2024", "2024-01-01", "2024-12-31")
    env.budget(fy["id"], "4000", "Donations", "INCOME", "5000.00")
    env.budget(fy["id"], "1000", "Operations", "EXPENSE", "10000.00")
    env.budget(fy["id"], "2000", "Supplies", "EXPENSE", "500.00")
    nxt = env.fy("2025", "2025-01-01", "2025-12-31")
    env.budget(nxt["id"], "1000", "Operations", "EXPENSE", "900.00")
    acct = env.account(opening="1000.00", primary=True, opening_balance_date="2024-01-01")
    save = env.account(opening="300.00", atype="SAVINGS", register_enabled=False, opening_balance_date="2024-01-01")
    sel = {o["label"]: o["id"] for o in env.selectable(fy["id"], "WITHDRAWAL") + env.selectable(fy["id"], "DEPOSIT")}
    sel25 = {o["label"]: o["id"] for o in env.selectable(nxt["id"], "WITHDRAWAL")}
    a, b = env.entity("Paper Shop"), env.entity("Ink Shop")
    d = {"fy": fy["id"], "next": nxt["id"], "acct": acct["id"], "save": save["id"], "ops": sel["1000 Operations"],
         "sup": sel["2000 Supplies"], "inc": sel["4000 Donations"], "ops25": sel25["1000 Operations"], "a": a["id"], "b": b["id"]}
    d["q1"] = env.txn(d["acct"], "WITHDRAWAL", [{"budget_id": d["ops"], "amount": "100.00", "description": "Paper"}],
                      date="2024-02-01", entity_id=a["id"], check_number="101")
    d["dep"] = env.txn(d["acct"], "DEPOSIT", [{"budget_id": d["inc"], "amount": "500.00", "description": "Gift"}], date="2024-06-05")
    d["dec"] = env.txn(d["acct"], "WITHDRAWAL", [{"budget_id": d["ops"], "amount": "40.00", "description": "Ink"}],
                       date="2024-12-20", entity_id=a["id"], check_number="102")
    r = env.bm.post(f"/api/bank-accounts/{d['save']}/balance", {"current_balance": "300.00", "reason": "Statement", "as_of_date": "2024-11-30"})
    assert r.status_code == 200, r.text
    env.approve(fy["id"])
    return d


def _fin(env, y, client=None):
    return (client or env.bm).post(f"/api/fiscal-years/{y['fy']}/finalize", {"confirm": True})


def _reopen(env, y, reason="Check 102 was for the wrong amount"):
    r = env.bm.post(f"/api/fiscal-years/{y['fy']}/reopen", {"reason": reason})
    assert r.status_code == 200, r.text
    return r.json()


def _rep(env, y, period="ANNUAL", **kw):
    r = env.auditor.get("/api/reports/period", params={"fiscal_year_id": y["fy"], "period": period, "format": "json", **kw})
    assert r.status_code == 200, r.text
    return r.json()


def _pdf(r) -> str:
    assert r.status_code == 200, r.text
    return " ".join(" ".join((p.extract_text() or "").split()) for p in PdfReader(io.BytesIO(r.content)).pages)


def _refused(r, code="FISCAL_YEAR_FINALIZED"):
    assert r.status_code == 409 and r.json()["error"]["code"] == code, r.text


def _get(env, t):
    return env.ru.get(f"/api/transactions/{t['id']}").json()


def _patch(env, t, **body):
    """As the register's form does: answers the confirmations it is asked for."""
    r = env.ru.patch(f"/api/transactions/{t['id']}", body)
    if r.status_code == 409 and r.json()["error"]["code"] == "CONFIRMATION_REQUIRED":
        r = env.ru.patch(f"/api/transactions/{t['id']}", {**body, "confirmations": [w["code"] for w in r.json()["error"]["warnings"]]})
    return r


def test_finalize_rules_and_final_reports(env, y, monkeypatch):
    fy = y["fy"]
    assert _rep(env, y)["preliminary"] is True
    # warned about: uncleared items and the savings account without a balance on the last day
    c = env.bm.get(f"/api/fiscal-years/{fy}").json()["finalization"]["check"]
    assert c["can_finalize"] and {w["code"] for w in c["warnings"]} == {"UNCLEARED_TRANSACTIONS", "NO_YEAR_END_BALANCE"}
    # confirmation first; only a Budget Manager
    r = env.bm.post(f"/api/fiscal-years/{fy}/finalize", {"confirm": False})
    _refused(r, "CONFIRMATION_REQUIRED")
    for other in (env.ru, env.bu, env.auditor, env.admin):
        assert _fin(env, y, other).status_code == 403
        assert other.post(f"/api/fiscal-years/{fy}/reopen", {"reason": "x"}).status_code == 403
    # not while the year is running, nor a Draft one
    import fmpoc.routers.fiscal_years as router
    monkeypatch.setattr(router, "_today", lambda: dt.date(2024, 12, 31))
    r = _fin(env, y)
    _refused(r, "FINALIZE_BLOCKED")
    assert [b["code"] for b in r.json()["error"]["blockers"]] == ["NOT_ENDED"]
    monkeypatch.undo()
    r = env.bm.post(f"/api/fiscal-years/{y['next']}/finalize", {"confirm": True})
    assert "NOT_APPROVED" in [b["code"] for b in r.json()["error"]["blockers"]]
    r = _fin(env, y)
    assert r.status_code == 200 and r.json()["finalized"] is True and r.json()["status"] == "APPROVED"
    assert r.json()["label"] == "FY2024 — Finalized"
    _refused(_fin(env, y), "FINALIZE_BLOCKED")
    # the reports are final; nothing to list
    rep = _rep(env, y)
    assert rep["preliminary"] is False and rep["changes"] is None
    o = env.auditor.get(f"/api/reports/period/options?fiscal_year_id={fy}").json()["periods"]
    assert o[-1]["id"] == "ANNUAL" and o[-1]["preliminary"] is False
    q = {"fiscal_year_id": fy, "period": "ANNUAL"}
    text = _pdf(env.auditor.get("/api/reports/period", params=q))
    assert "Final — as of December 31, 2024" in text and "Preliminary" not in text and "Changes since finalized" not in text
    r = env.auditor.get("/api/reports/period", params={**q, "format": "pptx"})
    slides = "\n".join(s.text_frame.text for sl in Presentation(io.BytesIO(r.content)).slides for s in sl.shapes if s.has_text_frame)
    assert "Final — as of December 31, 2024" in slides and "Preliminary" not in slides
    text = _pdf(env.auditor.get(f"/api/reports/audit?fiscal_year_id={fy}"))
    assert "Finalized for reporting" in text and "Changes since finalized" not in text
    ev = env.auditor.get("/api/audit-events?action=FISCAL_YEAR_FINALIZED").json()["items"]
    assert len(ev) == 1


def test_finalized_allowed_edits(env, y):
    assert _fin(env, y).status_code == 200
    t = _get(env, y["q1"])
    assert t["finalized_fiscal_year"]["display_name"] == "FY2024" and t["closed_fiscal_year_protected"] is False
    al = t["allocations"][0]
    # the whole form, as the register sends it: entity, clear date, notes and description
    r = _patch(env, t, transaction_date=t["transaction_date"], check_number="101", entity_id=y["b"], clear_date="2025-01-09",
               notes="Payee corrected", electronic_payment=False, payment_method=None, payment_method_other=None,
               payment_reference=None, allocations=[{"id": al["id"], "budget_id": al["budget"]["id"], "amount": "100.00",
                                                     "fiscal_year_id": y["fy"], "description": "Paper, two boxes", "notes": "n"}])
    assert r.status_code == 200, r.text
    t = r.json()
    assert (t["clear_date"], t["notes"], t["entity"]["id"]) == ("2025-01-09", "Payee corrected", y["b"])
    assert t["allocations"][0]["description"] == "Paper, two boxes"
    # the clear date can be corrected and removed; a deposit's entity too
    assert _patch(env, t, clear_date=None).status_code == 200
    assert _patch(env, y["dep"], entity_id=y["a"]).status_code == 200
    assert env.ru.post(f"/api/transactions/{t['id']}/notes", {"note": "Called the bank"}).status_code == 200
    env.fy_doc(y["fy"], "AUDIT_SIGNOFF", "signoff.pdf")
    assert _rep(env, y)["changes"] is None


def test_finalized_locks(env, y):
    assert _fin(env, y).status_code == 200
    t = _get(env, y["q1"])
    al = t["allocations"][0]
    line = {"id": al["id"], "budget_id": al["budget"]["id"], "amount": "100.00", "description": "Paper"}
    before = _get(env, t)
    for body in ({"check_number": "109"}, {"check_number": None}, {"transaction_date": "2024-02-02"}, {"transaction_date": "2025-02-02"},
                 {"allocations": [{**line, "amount": "100.01"}]}, {"allocations": [{**line, "budget_id": y["sup"]}]},
                 {"allocations": [{**line, "budget_id": y["ops25"]}]},
                 {"allocations": [{**line, "invoice_number": "INV-1"}]}, {"allocations": [{**line, "invoice_date": "2024-01-30"}]},
                 {"allocations": [{**line, "amount": "60.00"}, {"budget_id": y["sup"], "amount": "40.00"}]},
                 {"electronic_payment": True, "payment_method": "ACH", "check_number": None},
                 {"transaction_type": "DEPOSIT", "check_number": None, "allocations": [{"budget_id": y["inc"], "amount": "100.00"}]}):
        _refused(_patch(env, t, **body))
    _refused(env.ru.post(f"/api/transactions/{t['id']}/void", {"reason": "Bounced", "confirm_irreversible": True}))
    assert _get(env, t) == before
    # no new transaction dated in the year (whatever its budget), nor charged to its budgets from the next year
    env.txn(y["acct"], "WITHDRAWAL", [{"budget_id": y["ops"], "amount": "1.00"}], date="2024-12-31", expect=409)
    env.txn(y["acct"], "WITHDRAWAL", [{"budget_id": y["ops25"], "amount": "1.00"}], date="2024-12-31", expect=409,
            confirmations=["CROSS_FY_ALLOCATION"])
    r = env.txn(y["acct"], "WITHDRAWAL", [{"budget_id": y["ops"], "amount": "1.00"}], date="2025-01-03", expect=409,
                confirmations=["CROSS_FY_ALLOCATION"])
    assert r["error"]["code"] == "FISCAL_YEAR_FINALIZED" and "nothing more can be charged" in r["error"]["message"]
    assert env.selectable(y["fy"], "WITHDRAWAL") == []
    # the next year goes on as usual
    n = env.txn(y["acct"], "WITHDRAWAL", [{"budget_id": y["ops25"], "amount": "5.00"}], date="2025-01-03")
    assert _patch(env, n, check_number="200").status_code == 200
    # and a transaction of the next year can't be moved into the finalized one
    _refused(_patch(env, n, transaction_date="2024-12-31"))
    # budgets, dated balances and opening balances
    bud = next(b for b in env.bm.get(f"/api/fiscal-years/{y['fy']}").json()["budgets"]["expense"] if b["code"] == "1000")
    _refused(env.bm.post(f"/api/budgets/{bud['id']}/unlock", {"reason": "More"}))
    u = f"/api/bank-accounts/{y['save']}/balance"
    _refused(env.bm.post(u, {"current_balance": "310.00", "reason": "Statement", "as_of_date": "2024-12-31"}))
    r = env.bm.post(u, {"current_balance": "311.00", "reason": "Statement", "as_of_date": "2025-01-31"})
    assert r.status_code == 200, r.text
    assert _rep(env, y)["accounts"][1]["end"] == 30000


def test_reopen_lists_changes_from_the_first_finalization(env, y):
    assert _fin(env, y).status_code == 200
    r = env.bm.post(f"/api/fiscal-years/{y['fy']}/reopen", {"reason": "  "})
    assert r.status_code == 422
    assert _reopen(env, y)["finalized"] is False
    assert _rep(env, y)["preliminary"] is True and _rep(env, y)["changes"] is None      # reopened, nothing changed
    t = _get(env, y["dec"])
    al = t["allocations"][0]
    assert _patch(env, t, allocations=[{"id": al["id"], "budget_id": al["budget"]["id"], "amount": "45.00", "description": "Ink"}]).status_code == 200
    new = env.txn(y["acct"], "WITHDRAWAL", [{"budget_id": y["sup"], "amount": "12.50", "description": "Tape"}], date="2024-12-30")
    assert _fin(env, y).status_code == 200
    # a second reopening: both are listed, from the first finalization on
    _reopen(env, y, "Deposit recorded twice")
    assert env.ru.post(f"/api/transactions/{y['dep']['id']}/void", {"reason": "Twice", "confirm_irreversible": True}).status_code == 200
    assert env.bm.post(f"/api/bank-accounts/{y['save']}/balance",
                       {"current_balance": "310.00", "reason": "Statement", "as_of_date": "2024-12-31"}).status_code == 200
    # a name isn't a figure (decision 7)
    assert _patch(env, y["q1"], entity_id=y["b"], notes="x").status_code == 200
    c = _rep(env, y)["changes"]                                                            # still reopened: changes so far
    assert len(c["groups"]) == 2 and c["groups"][1]["finalized_again_at"] is None
    assert _fin(env, y).status_code == 200
    rep = _rep(env, y)
    c = rep["changes"]
    assert rep["preliminary"] is False and [g["reason"] for g in c["groups"]] == ["Check 102 was for the wrong amount", "Deposit recorded twice"]
    g1, g2 = ([(i["kind"], i["ref"], i["change"], i["details"], i["effect"]) for i in g["items"]] for g in c["groups"])
    assert g1 == [("TRANSACTION", f"#{t['id']}", "Changed", ["Amount: $40.00 to $45.00"], -500),
                  ("TRANSACTION", f"#{new['id']}", "Added", ["Withdrawal $12.50: 2000 Supplies $12.50"], -1250)]
    assert g2[0] == ("TRANSACTION", f"#{y['dep']['id']}", "Voided", ["Was deposit $500.00"], -50000)
    assert g2[1][0] == "BALANCE" and g2[1][3] == ["Balance on 2024-12-31: $300.00 to $310.00"] and g2[1][4] == 1000 and len(g2) == 2
    # every effect adds up to the difference in total cash
    assert sum(i[4] for i in g1 + g2) == c["after"]["cash"] - c["before"]["cash"]
    # the totals then and now are those of the report itself
    assert c["before"] == {"in": 50000, "out": 14000, "net": 36000, "cash": 166000}
    assert c["after"] == {"in": 0, "out": 15750, "net": -15750, "cash": 115250}
    assert c["after"]["cash"] == rep["highlights"]["total_cash"] and c["after"]["net"] == rep["cash_flow"]["period"]["net"]
    # a quarter lists only what affects its figures (AC-FY-FINAL-004)
    assert _rep(env, y, "Q1")["changes"] is None
    q2 = _rep(env, y, "Q2")["changes"]
    assert [i["ref"] for g in q2["groups"] for i in g["items"]] == [f"#{y['dep']['id']}"]
    # in every Fiscal Year report
    p = {"fiscal_year_id": y["fy"], "period": "ANNUAL"}
    for text in (_pdf(env.auditor.get("/api/reports/period", params=p)), _pdf(env.auditor.get(f"/api/reports/audit?fiscal_year_id={y['fy']}")),
                 _pdf(env.auditor.get(f"/api/reports/fy-close?fiscal_year_id={y['fy']}"))):
        for want in ("Changes since finalized", "Deposit recorded twice", "$40.00 to $45.00", "Effect on cash"):
            assert want in text, want
    deck = Presentation(io.BytesIO(env.auditor.get("/api/reports/period", params={**p, "format": "pptx"}).content))
    cells = [c_.text for sl in deck.slides for s in sl.shapes if s.has_table for row in s.table.rows for c_ in row.cells]
    assert "Effect on cash" in cells and any("$40.00 to $45.00" in x for x in cells)
    ev = env.auditor.get("/api/audit-events?action=FISCAL_YEAR_REOPENED").json()["items"]
    assert len(ev) == 2 and "Deposit recorded twice" in str(ev)


def test_close_after_finalizing(env, y):
    assert _fin(env, y).status_code == 200
    for k in ("q1", "dep", "dec"):
        assert _patch(env, y[k], clear_date="2025-01-08").status_code == 200
    env.fy_doc(y["fy"], "AUDIT_SIGNOFF", "signoff.pdf")
    r = env.bm.post(f"/api/fiscal-years/{y['fy']}/close", {"confirm_reviewed": True})
    assert r.status_code == 200 and r.json()["status"] == "CLOSED" and r.json()["finalized"] is False, r.text
    assert _rep(env, y)["preliminary"] is False
    _refused(env.bm.post(f"/api/fiscal-years/{y['fy']}/reopen", {"reason": "x"}), "FISCAL_YEAR_CLOSED")
    _refused(_patch(env, y["q1"], notes="late"), "FISCAL_YEAR_CLOSED")      # closed stays stricter than finalized


def test_close_while_reopened_keeps_the_changes(env, y):
    assert _fin(env, y).status_code == 200
    _reopen(env, y)
    assert env.ru.post(f"/api/transactions/{y['dec']['id']}/void", {"reason": "Lost", "confirm_irreversible": True}).status_code == 200
    for k in ("q1", "dep"):
        assert _patch(env, y[k], clear_date="2025-01-08").status_code == 200
    env.fy_doc(y["fy"], "AUDIT_SIGNOFF", "signoff.pdf")
    assert env.bm.post(f"/api/fiscal-years/{y['fy']}/close", {"confirm_reviewed": True}).status_code == 200
    rep = _rep(env, y)
    assert rep["preliminary"] is False and rep["changes"]["count"] == 1
    assert rep["changes"]["groups"][0]["finalized_again_at"] is not None


def test_events_of_a_finalized_year(env, y):
    """Its events' figures are locked; proceeds that arrive in the next year can still be linked (#588)."""
    assert env.admin.put("/api/system/modules", {"fundraisers": True}).status_code == 200
    inc = next(b for b in env.bm.get(f"/api/fiscal-years/{y['fy']}").json()["budgets"]["income"] if b["code"] == "4000")
    f = {"name": "County Fair", "start_date": "2024-06-01", "end_date": "2024-06-05", "budget_ids": [inc["id"]], "proceeds_later": True}
    r = env.bm.post("/api/fundraisers", f)
    assert r.status_code == 201, r.text
    fid, aid = r.json()["id"], y["dep"]["allocations"][0]["id"]
    nb = env.budget(y["next"], "4000", "Donations", "INCOME", "100.00")
    assert nb
    leaf = {o["label"]: o["id"] for o in env.selectable(y["next"], "DEPOSIT")}["4000 Donations"]
    late = env.txn(y["acct"], "DEPOSIT", [{"budget_id": leaf, "amount": "75.00", "description": "Fair check"}], date="2025-04-10")
    assert _fin(env, y).status_code == 200
    out = {"excluded": True, "exclusion_reason": "Not the fair"}
    _refused(env.bm.put(f"/api/fundraisers/{fid}/lines/{aid}", out))
    _refused(env.bm.post(f"/api/fundraisers/{fid}/cancel", {"reason": "Rain"}))
    r = env.ru.post(f"/api/fundraisers/{fid}/proceeds-lines", {"allocation_id": late["allocations"][0]["id"]})
    assert r.status_code == 201, r.text
    _reopen(env, y)
    r = env.bm.put(f"/api/fundraisers/{fid}/lines/{aid}", out)
    assert r.status_code == 200, r.text
    items = _rep(env, y)["changes"]["groups"][0]["items"]
    assert [(i["kind"], i["title"], i["details"]) for i in items] == [
        ("EVENT", "County Fair", ["Gross $500.00 to $0.00; net $500.00 to $0.00"])]
