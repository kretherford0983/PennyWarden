"""2.7.0 (#673): Required documentation settings. AC-REQDOC-001..009 (the hints, AC-REQDOC-008, are an E2E check)."""
import io

from conftest import ADMIN, Api, PASSWORD, unique_pdf
from pypdf import PdfReader

URL = "/api/system/required-documentation"


def _upload(env, fy_id, document_type):
    r = env.bm.c.post(f"/api/attachments?owner_type=fiscal_year&owner_id={fy_id}&document_type={document_type}",
                      files={"file": ("doc.pdf", unique_pdf(), "application/pdf")}, headers={"X-CSRF-Token": env.bm.csrf})
    assert r.status_code == 201, r.text


def _check(env, fy_id):
    j = env.bm.get(f"/api/fiscal-years/{fy_id}/closure-check").json()
    return {b["code"] for b in j["blockers"]}, {w["code"]: w for w in j["warnings"]}


def _relax_all(env):
    r = env.admin.put(URL, {"require_approval_document": False, "require_audit_signoff": False,
                            "require_cleared_to_close": False, "confirm_text": "allow uncleared"})
    assert r.status_code == 200, r.text
    return r.json()


def test_defaults_behave_as_before(env, base):
    """AC-REQDOC-001: all three on by default; approval and closing are blocked exactly as before."""
    s = env.bu.get(URL).json()            # every role can read it
    assert s["require_approval_document"] and s["require_audit_signoff"] and s["require_cleared_to_close"]
    fy = base["fy"]["id"]
    r = env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": True})
    assert r.status_code == 409 and r.json()["error"]["code"] == "APPROVAL_DOCUMENT_REQUIRED"
    env.txn(base["acct"]["id"], "WITHDRAWAL", [{"budget_id": base["exp_leaf"], "amount": "5.00"}])
    env.approve(fy)
    blockers, warnings = _check(env, fy)
    assert {"UNCLEARED_TRANSACTIONS", "NO_AUDIT_SIGNOFF"} <= blockers
    assert not any(w.get("not_required") for w in warnings.values())
    detail = env.bm.get(f"/api/fiscal-years/{fy}").json()
    assert detail["approved_relaxed"] == [] and detail["approved_requirements"]["relaxed"] == []


def test_only_the_administrator_changes_it_and_it_is_audited(env):
    """AC-REQDOC-007."""
    for who in (env.bm, env.bu, env.ru, env.auditor):
        assert who.put(URL, {"require_audit_signoff": False}).status_code == 403
    r = env.admin.put(URL, {"require_audit_signoff": False})
    assert r.status_code == 200 and r.json()["require_audit_signoff"] is False
    assert env.admin.put(URL, {"require_audit_signoff": False}).status_code == 200      # no change: not audited again
    ev = env.auditor.get("/api/audit-events?action=REQUIRED_DOCUMENTATION_CHANGED").json()["items"]
    assert len(ev) == 1


def test_turning_off_uncleared_needs_the_typed_confirmation(env):
    """AC-REQDOC-009: without ALLOW UNCLEARED (any case) nothing changes; re-checking needs no confirmation."""
    for body in ({"require_cleared_to_close": False},
                 {"require_cleared_to_close": False, "confirm_text": "allow"},
                 {"require_cleared_to_close": False, "require_audit_signoff": False, "confirm_text": ""}):
        r = env.admin.put(URL, body)
        assert r.status_code == 422 and r.json()["error"]["code"] == "CONFIRMATION_TEXT_REQUIRED"
    s = env.admin.get(URL).json()
    assert s["require_cleared_to_close"] is True and s["require_audit_signoff"] is True     # nothing changed
    assert env.admin.put(URL, {"require_cleared_to_close": False, "confirm_text": " Allow Uncleared "}).status_code == 200
    ev = env.auditor.get("/api/audit-events?action=REQUIRED_DOCUMENTATION_CHANGED").json()["items"]
    assert len(ev) == 1 and "uncleared_confirmed" in str(ev[0])
    assert env.admin.put(URL, {"require_cleared_to_close": True}).status_code == 200


def test_approve_without_a_document_when_not_required(env, base):
    """AC-REQDOC-002: allowed with a warning; recorded with the year."""
    env.admin.put(URL, {"require_approval_document": False})
    fy = base["fy"]["id"]
    r = env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": False})
    assert r.status_code == 409 and r.json()["error"]["code"] == "CONFIRMATION_REQUIRED"
    assert "APPROVAL_NOT_REQUIRED" in {w["code"] for w in r.json()["error"]["warnings"]}
    r = env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": True})
    assert r.status_code == 200 and r.json()["status"] == "APPROVED"
    j = env.bm.get(f"/api/fiscal-years/{fy}").json()
    assert j["approved_requirements"]["relaxed"] == ["APPROVAL_DOCUMENT"]
    assert j["approved_requirements"]["settings"]["require_approval_document"] is False
    assert j["approved_relaxed"] == ["Approved without an approval document: not required by this organization's settings."]


def test_no_approval_document_mark_still_works_when_not_required(env, base):
    """Decision 4: the per-year mark stays optional; with it, nothing is recorded as relaxed."""
    env.admin.put(URL, {"require_approval_document": False})
    fy = base["fy"]["id"]
    env.bm.post(f"/api/fiscal-years/{fy}/approval-no-attachment", {"no_attachment": True, "reason": "Oral vote"})
    assert env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": True}).status_code == 200
    assert env.bm.get(f"/api/fiscal-years/{fy}").json()["approved_relaxed"] == []


def test_close_relaxed_and_clear_after_close(env, base):
    """AC-REQDOC-003/004/005: closes with warnings, recorded and printed; then only the clear date can be set."""
    _relax_all(env)
    fy = base["fy"]["id"]
    u = env.txn(base["acct"]["id"], "WITHDRAWAL", [{"budget_id": base["exp_leaf"], "amount": "7.00"}])
    assert env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": True}).status_code == 200
    blockers, warnings = _check(env, fy)
    assert blockers == set()
    for code in ("UNCLEARED_TRANSACTIONS", "NO_AUDIT_SIGNOFF", "APPROVAL_DOCUMENT_MISSING"):
        assert warnings[code]["not_required"] is True
    r = env.bm.post(f"/api/fiscal-years/{fy}/close", {"confirm_reviewed": True})
    assert r.status_code == 200 and r.json()["status"] == "CLOSED"
    j = env.bm.get(f"/api/fiscal-years/{fy}").json()
    rec = j["closed_requirements"]
    assert set(rec["relaxed"]) == {"UNCLEARED_TRANSACTIONS", "AUDIT_SIGNOFF", "APPROVAL_DOCUMENT"}
    assert rec["uncleared_transaction_ids"] == [u["id"]]
    assert "Closed without an Audit Signoff: not required by this organization's settings." in j["closed_relaxed"]
    ev = env.auditor.get(f"/api/audit-events?action=FISCAL_YEAR_CLOSED&object_id={fy}").json()["items"]
    assert ev and "closed_requirements" in str(ev[0])
    # the Close report says so (AC-REQDOC-004)
    pdf = env.bm.get(f"/api/reports/fy-close?fiscal_year_id={fy}&include_toc=false")
    assert pdf.status_code == 200
    text = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf.content)).pages).split())
    assert "Closed without an Audit Signoff: not required by this organization's settings." in text
    assert "Closed with 1 uncleared transaction(s)" in text
    # clear-only after close (AC-REQDOC-005)
    t = env.ru.get(f"/api/transactions/{u['id']}").json()
    assert t["closed_fiscal_year_protected"] is True and t["clearable_after_close"] is True
    r = env.ru.patch(f"/api/transactions/{u['id']}", {"notes": "x", "clear_date": "2026-08-09"})
    assert r.status_code == 409 and r.json()["error"]["code"] == "FISCAL_YEAR_CLOSED"
    r = env.ru.patch(f"/api/transactions/{u['id']}", {"allocations": [
        {"id": u["allocations"][0]["id"], "budget_id": base["exp_leaf"], "amount": "9.00"}]})
    assert r.status_code == 409
    assert env.ru.patch(f"/api/transactions/{u['id']}", {"clear_date": "2026-07-01"}).status_code == 422   # before the date
    r = env.ru.patch(f"/api/transactions/{u['id']}", {"clear_date": "2026-08-09"})
    assert r.status_code == 200 and r.json()["clear_date"] == "2026-08-09", r.text
    t = env.ru.get(f"/api/transactions/{u['id']}").json()
    assert t["clearable_after_close"] is False
    assert env.ru.patch(f"/api/transactions/{u['id']}", {"clear_date": "2026-08-10"}).status_code == 409    # once only
    ev = env.auditor.get(f"/api/audit-events?action=TRANSACTION_CLEARED_AFTER_CLOSE&object_id={u['id']}").json()["items"]
    assert len(ev) == 1


def test_a_cleared_transaction_in_a_closed_year_stays_immutable(env, base):
    """Only transactions uncleared at closing qualify."""
    _relax_all(env)
    fy = base["fy"]["id"]
    c = env.txn(base["acct"]["id"], "WITHDRAWAL", [{"budget_id": base["exp_leaf"], "amount": "3.00"}], clear_date="2026-08-02")
    env.bm.post(f"/api/fiscal-years/{fy}/approve", {"confirm_irreversible": True})
    assert env.bm.post(f"/api/fiscal-years/{fy}/close", {"confirm_reviewed": True}).status_code == 200
    assert env.ru.get(f"/api/transactions/{c['id']}").json()["clearable_after_close"] is False
    r = env.ru.patch(f"/api/transactions/{c['id']}", {"clear_date": "2026-08-03", "confirmations": ["CLEARED_EDIT"]})
    assert r.status_code == 409


def test_setup_screens_set_it(anon):
    """AC-REQDOC-006: the setup screens' choices, with the same confirmation for Uncleared Transactions."""
    anon.pre_csrf()
    body = {**ADMIN, "required_documentation": {"require_audit_signoff": False, "require_cleared_to_close": False}}
    r = anon.post("/api/system/initialize", body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "CONFIRMATION_TEXT_REQUIRED"
    body["required_documentation"]["confirm_text"] = "ALLOW UNCLEARED"
    r = anon.post("/api/system/initialize", body)
    assert r.status_code == 200, r.text
    me = anon.get("/api/auth/me").json()
    anon.csrf = me["csrf_token"]
    if me.get("mfa_pending") == "QUESTIONS":
        anon.setup_questions()
    s = anon.get(URL).json()
    assert s == {"require_approval_document": True, "require_audit_signoff": False, "require_cleared_to_close": False,
                 "confirm_text": "ALLOW UNCLEARED"}
