"""2.6.0 (#623): optional table of contents for the End of Year Audit and Fiscal Year Close reports.

Decisions (Kyle, 2026-12-07): printed after the last page, numbered i, ii... and outside the page count, so the
report's page n is the PDF's page n; Audit and Close reports only; an "Include table of contents" option, on by
default (the copy saved at closing includes it); clickable lines and PDF bookmarks; every top-level part (Fiscal Year
Review, Fiscal Year documents, Budgets, each account, the Fundraisers / Invoices / Donations sections, the signature
page), the events as bookmarks only.

BR-RPT-TOC-001/002, AC-RPT-TOC-001..006 (docs/implementation-notes.md).
"""
from __future__ import annotations

import io
import re

from pypdf import PdfReader

from test_v240_invoice_reports import rb  # noqa: F401


def _pdf(r) -> PdfReader:
    assert r.status_code == 200, r.text[:300]
    return PdfReader(io.BytesIO(r.content))


def _texts(rd: PdfReader) -> list[str]:
    return [p.extract_text() or "" for p in rd.pages]


def _toc_lines(text: str) -> dict[str, int]:
    """'Fiscal Year Review ........ 2' -> {'Fiscal Year Review': 2} (extraction may put the number before the dots)."""
    out = {}
    for ln in text.splitlines():
        m = re.match(r"^(.*?)\s*(\d+)?\s*\.{3,}\s*(\d+)?\s*$", ln)
        if m and (m.group(2) or m.group(3)):
            out[m.group(1).strip()] = int(m.group(2) or m.group(3))
    return out


def _two_accounts(env, base):
    other = env.account(opening="0.00", account_name="Building Fund Savings")
    env.txn(other["id"], "WITHDRAWAL", [{"budget_id": base["exp_leaf"], "amount": "1.00"}], date="2026-09-01")
    return other


# ------------------------------------------------------------------ AC-RPT-TOC-001: at the end, outside the page count
def test_close_report_has_the_contents_at_the_end_outside_the_page_count(env, base, rb):
    _two_accounts(env, base)
    rd = _pdf(env.bm.get("/api/reports/fy-close", params={"fiscal_year_id": base["fy"]["id"]}))
    texts = _texts(rd)
    n = len(rd.pages)
    assert texts[-1].startswith("Table of contents") and not any(t.startswith("Table of contents") for t in texts[:-1])
    main = n - 1
    # every report page counts only the report's own pages; the contents page is numbered i
    assert f"Page 1 of {main}" in texts[0] and f"Page {main} of {main}" in texts[main - 1]
    assert f"Page {n} of" not in texts[-1] and re.search(r"Table of contents\s+i\s*$", texts[-1])
    # page labels: 1..N for the report, i for the contents
    assert rd.page_labels[:main] == [str(i) for i in range(1, main + 1)] and rd.page_labels[main] == "i"
    # the audit event keeps the report's own page count
    ev = env.auditor.get("/api/audit-events?action=REPORT_GENERATED").json()["items"][0]["after"]
    assert ev["pages"] == main and ev["toc_pages"] == 1


# ------------------------------------------------------------------ AC-RPT-TOC-002: entries point at their first pages
def test_contents_lines_point_at_the_first_page_of_each_part(env, base, rb):
    _two_accounts(env, base)
    rd = _pdf(env.bm.get("/api/reports/fy-close", params={"fiscal_year_id": base["fy"]["id"]}))
    texts = _texts(rd)
    lines = _toc_lines(texts[-1])
    assert lines["Fiscal Year Review"] == 2
    assert texts[lines["Fiscal Year Review"] - 1].startswith("Fiscal Year Review")
    assert texts[lines["Fiscal Year documents"] - 1].startswith("Fiscal Year documents")
    assert "Fiscal Year Budgets" in lines
    accounts = [k for k in lines if "******" in k]
    assert len(accounts) == 2
    for k in accounts:
        assert texts[lines[k] - 1].startswith("Start of transactions")
    inv = next(k for k in lines if k.startswith("Invoices - FY"))
    assert texts[lines[inv] - 1].startswith("Start of invoices")
    order = [lines[k] for k in lines]
    assert order == sorted(order)


# ------------------------------------------------------------------ AC-RPT-TOC-003: links and bookmarks
def test_contents_lines_link_to_their_pages_and_the_pdf_has_bookmarks(env, base, rb):
    _two_accounts(env, base)
    rd = _pdf(env.bm.get("/api/reports/fy-close", params={"fiscal_year_id": base["fy"]["id"]}))
    n = len(rd.pages)
    index = {p.indirect_reference.idnum: i for i, p in enumerate(rd.pages)}
    lines = _toc_lines(rd.pages[-1].extract_text())
    annots = [a.get_object() for a in rd.pages[-1].get("/Annots") or []]
    targets = sorted(index[a["/Dest"][0].idnum] + 1 for a in annots if a.get("/Subtype") == "/Link")
    assert targets == sorted(lines.values())
    titles = [o.title for o in rd.outline if not isinstance(o, list)]
    assert titles[0] == "Fiscal Year Review" and titles[-1] == "Table of contents"
    assert rd.get_destination_page_number(rd.outline[-1]) == n - 1


# ------------------------------------------------------------------ AC-RPT-TOC-004: optional
def test_contents_can_be_left_out(env, base, rb):
    url, fy = "/api/reports/fy-close", base["fy"]["id"]
    with_toc = _pdf(env.bm.get(url, params={"fiscal_year_id": fy}))
    without = _pdf(env.bm.get(url, params={"fiscal_year_id": fy, "include_toc": "false"}))
    assert len(without.pages) == len(with_toc.pages) - 1
    assert not any(t.startswith("Table of contents") for t in _texts(without))
    # the bookmarks stay (they don't add pages); no page labels are needed without roman pages
    assert [o.title for o in without.outline if not isinstance(o, list)][0] == "Fiscal Year Review"
    audit = _pdf(env.bu.get("/api/reports/audit", params={"fiscal_year_id": fy, "include_toc": "false"}))
    assert not any(t.startswith("Table of contents") for t in _texts(audit))


# ------------------------------------------------------------------ AC-RPT-TOC-005: audit report, one account, signature
def test_audit_report_lists_its_own_parts(env, base, rb):
    other = _two_accounts(env, base)
    rd = _pdf(env.bu.get("/api/reports/audit", params={"fiscal_year_id": base["fy"]["id"], "bank_account_id": other["id"]}))
    lines = _toc_lines(rd.pages[-1].extract_text())
    assert "Fiscal Year documents" not in lines                      # the Close report's only
    assert len([k for k in lines if "******" in k]) == 1
    assert not any(k.startswith("Invoices - ") for k in lines)        # no invoice money in this account


def test_signature_page_is_listed(env, base, rb):
    st = env.bm.post("/api/reports/signature-templates", {"text": "We reviewed this report."})
    assert st.status_code in (200, 201), st.text
    rd = _pdf(env.bu.get("/api/reports/audit", params={"fiscal_year_id": base["fy"]["id"], "signature_page": "true",
                                                       "signature_template_id": st.json()["id"]}))
    texts = _texts(rd)
    lines = _toc_lines(texts[-1])
    assert "We reviewed this report." in texts[lines["Audit review signatures"] - 1]
