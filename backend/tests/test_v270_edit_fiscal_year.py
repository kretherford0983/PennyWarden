"""2.7.0 (#698): edit a Draft Fiscal Year; a typed FY prefix is dropped. AC-FY-EDIT-001..006."""
import pytest
from sqlalchemy import text


def patch(api, fy_id, **body):
    return api.patch(f"/api/fiscal-years/{fy_id}", body)


def codes(r):
    return {w["code"] for w in r.json()["error"]["warnings"]}


def test_ac_fy_edit_001_rename_draft_is_audited(env):
    fy = env.fy("2027")
    r = patch(env.bm, fy["id"], identifier="2027A")
    assert r.status_code == 200 and r.json()["display_name"] == "FY2027A"
    assert [f["display_name"] for f in env.bm.get("/api/fiscal-years").json()] == ["FY2027A"]
    with env.app.state.session_factory() as db:
        n = db.execute(text("select count(*) from audit_event where action='FISCAL_YEAR_UPDATED'")).scalar()
    assert n == 1


def test_ac_fy_edit_002_corrects_an_existing_double_prefix(env):
    fy = env.fy("2027")
    with env.app.state.session_factory() as db:      # as saved before 2.7.0
        db.execute(text("update fiscal_year set identifier='FY2027', display_name='FYFY2027'"))
        db.commit()
    r = patch(env.bm, fy["id"], identifier="2027")
    assert r.status_code == 200 and (r.json()["identifier"], r.json()["display_name"]) == ("2027", "FY2027")


@pytest.mark.parametrize("typed", ["2027", "FY2027", "fy2027", "FY 2027", "FY-2027", " FYFY2027 "])
def test_ac_fy_edit_003_typed_prefix_is_dropped(env, typed):
    assert env.fy(typed)["display_name"] == "FY2027"


def test_ac_fy_edit_003_prefix_alone_is_refused(env):
    body = {"identifier": "FY", "start_date": "2026-07-01", "end_date": "2027-06-30"}
    r = env.bm.post("/api/fiscal-years", body)
    assert r.status_code == 422 and "after FY" in r.json()["error"]["errors"][0]["message"]


def test_ac_fy_edit_004_duplicate_after_dropping(env):
    env.fy("2027")
    fy = env.fy("2028", "2027-07-01", "2028-06-30")
    r = patch(env.bm, fy["id"], identifier="FY2027")
    assert r.status_code == 409 and r.json()["error"]["code"] == "DUPLICATE_IDENTIFIER"


def test_ac_fy_edit_005_date_change_needs_confirmation(env):
    env.fy("2027")
    fy = env.fy("2028", "2027-07-01", "2028-06-30")
    dates = {"start_date": "2027-08-01", "end_date": "2028-06-30"}
    r = patch(env.bm, fy["id"], **dates)
    assert r.status_code == 409 and codes(r) == {"FY_GAP"}
    assert patch(env.bm, fy["id"], **dates, confirmations=["FY_GAP"]).json()["start_date"] == "2027-08-01"


def test_ac_fy_edit_005_year_does_not_overlap_itself(env):
    fy = env.fy("2027")
    body = {"start_date": "2026-07-01", "end_date": "2027-05-31"}
    check = "/api/fiscal-years/continuity-check"
    assert env.bm.post(check, body).json()["warnings"][0]["code"] == "FY_OVERLAP"
    assert env.bm.post(check, {**body, "fiscal_year_id": fy["id"]}).json()["warnings"] == []


def test_ac_fy_edit_005_transactions_left_outside_need_confirmation(env, base):
    env.txn(base["acct"]["id"], "WITHDRAWAL", [{"budget_id": base["exp_leaf"], "amount": "5.00"}], date="2026-08-01")
    fy = base["fy"]["id"]
    r = patch(env.bm, fy, start_date="2026-09-01")
    assert r.status_code == 409 and codes(r) == {"FY_TRANSACTIONS_OUTSIDE"}
    assert env.bm.get(f"/api/fiscal-years/{fy}").json()["start_date"] == "2026-07-01"
    r = patch(env.bm, fy, start_date="2026-09-01", confirmations=["FY_TRANSACTIONS_OUTSIDE"])
    assert r.status_code == 200 and r.json()["exception_confirmed"] is None
    assert env.bm.get(f"/api/fiscal-years/{fy}").json()["budgets"]["expense"][0]["outside_fiscal_year"] == "5.00"


def test_ac_fy_edit_006_only_budget_managers_and_drafts(env, base):
    fy = base["fy"]["id"]
    for api in (env.bu, env.ru):
        assert patch(api, fy, identifier="2030").status_code == 403
    env.approve(fy)
    assert patch(env.bm, fy, identifier="2030").status_code == 409
