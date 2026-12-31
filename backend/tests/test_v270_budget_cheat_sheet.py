"""2.7.0 (#711): the Budget cheat sheet, from Kyle's sample. AC-RPT-CHEAT-001..003."""
import io

from pypdf import PdfReader

from fmpoc.services import report_grouping as rg

URL = "/api/reports/budget-cheat-sheet"


def lines(r):
    assert r.status_code == 200, r.text
    rd = PdfReader(io.BytesIO(r.content))
    return len(rd.pages), [" ".join(x.split()) for p in rd.pages for x in p.extract_text().splitlines()]


def test_ac_rpt_cheat_001_lists_what_the_register_offers(env):
    f = env.fy("2027", "2026-07-01", "2027-06-30")
    inc = env.budget(f["id"], "100", "Fundraisers", "INCOME", "900.00")
    env.budget(f["id"], "01", "Raffle", amount="100.00", parent=inc["id"])
    env.budget(f["id"], "12", "Maintenance")
    env.budget(f["id"], "9", "Dues & Fees")
    top = env.budget(f["id"], "50", "Fundraisers", amount="300.00")
    env.budget(f["id"], "02", "Golf", amount="100.00", parent=top["id"])
    env.budget(f["id"], "01", "Steak Fry", amount="100.00", parent=top["id"])
    full = env.budget(f["id"], "60", "All split", amount="10.00")
    env.budget(f["id"], "01", "Part", amount="10.00", parent=full["id"])
    rej = env.budget(f["id"], "70", "Turned down")
    env.bm.post(f"/api/budgets/{rej['id']}/reject", {"reason": "no"})
    pages, text = lines(env.ru.get(f"{URL}?fiscal_year_id={f['id']}"))
    joined = " ".join(text)
    want = ["2027 Budgets", "Draft", "Income", "100-01 Raffle", "100-00 Fundraisers (Other)", "Expense", "9 Dues & Fees",
            "12 Maintenance", "50-01 Steak Fry", "50-02 Golf", "50-00 Fundraisers (Other)", "60-01 Part"]
    at = [joined.find(w) for w in want]
    assert pages == 1 and -1 not in at and at == sorted(at), (joined, at)
    assert "Turned down" not in joined and "All split" not in joined and "$" not in joined
    env.approve(f["id"])
    assert "Draft" not in " ".join(lines(env.bu.get(f"{URL}?fiscal_year_id={f['id']}"))[1])


def test_ac_rpt_cheat_002_access_and_audit(env, base):
    q = f"{URL}?fiscal_year_id={base['fy']['id']}"
    assert env.admin.get(q).status_code == 403
    assert env.ru.get(q + "&download=true").headers["content-disposition"].startswith("attachment")
    ev = env.auditor.get("/api/audit-events?action=REPORT_GENERATED").json()["items"]
    assert ev[0]["after"]["report"] == "BUDGET_CHEAT_SHEET"


def test_ac_rpt_cheat_003_one_page_and_long_lists(env):
    f = env.fy("2027", "2026-07-01", "2027-06-30")
    def add(a, b, kind):
        for i in range(a, b):
            env.budget(f["id"], str(i), f"Budget number {i}", kind, "1.00")
    add(100, 110, "INCOME")
    add(10, 60, "EXPENSE")
    assert lines(env.ru.get(f"{URL}?fiscal_year_id={f['id']}"))[0] == 1
    add(200, 290, "EXPENSE")
    pages, text = lines(env.ru.get(f"{URL}?fiscal_year_id={f['id']}"))
    assert pages > 1 and any("289 Budget number 289" in x for x in text)


def test_a_saved_grouping_gets_it_next_to_the_proposal():
    cats = rg._complete([{"id": "x", "name": "Mine", "reports": ["planning-sheet", "count-sheet"]}])
    assert cats[0]["reports"] == ["planning-sheet", "budget-proposal", "budget-cheat-sheet", "count-sheet"]
