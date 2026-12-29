"""2.7.0 (#711): the Budget cheat sheet - a Fiscal Year's budget IDs and names on one page, to keep beside the register.

BR-RPT-CHEAT-001: it lists what the Register offers (`budgets.selectable`), without Budget 0 and without amounts. A budget
with sub-budgets is listed as its sub-budgets, Other last and named after it: "50-00 Fundraisers (Other)".
"""
from __future__ import annotations

import io
import os
import tempfile
from xml.sax.saxutils import escape

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
from reportlab.platypus.doctemplate import LayoutError
from sqlalchemy.orm import Session

from ..errors import validation
from ..models import Budget, FiscalYear
from . import budgets as bsvc
from .budget_history import _sort_code
from .common import budget_display_code
from .fundraiser_summary import safe_name
from .reports import FRAME_W, PM, S, _AuditDoc, _Mark, _stamp_and_write


def build(db: Session, ws_id: int, fy: FiscalYear) -> dict:
    if fy.status == "CLOSED":
        raise validation("The cheat sheet is for Draft and Approved Fiscal Years.", "fiscal_year_id")
    out: dict[str, list] = {"INCOME": [], "EXPENSE": []}
    for o in bsvc.selectable(db, ws_id, fy, None):
        if o["is_budget_zero"]:
            continue
        b = db.get(Budget, o["id"])
        p = db.get(Budget, b.parent_budget_id) if b.parent_budget_id else None
        if b.is_other and p is not None:
            simple = not bsvc.children_of(db, p)[0]          # a budget without sub-budgets is just itself
            code, name = (p.parent_code, p.name) if simple else (budget_display_code(b, p), f"{p.name} (Other)")
        else:
            code, name = budget_display_code(b, p), b.name
        out[b.budget_type].append(((_sort_code((p or b).parent_code), b.is_other, _sort_code(code)), {"code": code, "name": name}))
    return {"title": f"{fy.identifier} Budgets", "draft": fy.status == "DRAFT", "fiscal_year": fy.display_name,
            **{k.lower(): [r for _k, r in sorted(v, key=lambda x: x[0])] for k, v in out.items()}}


def _section(name: str, rows: list[dict], size: float, width: float) -> list:
    st = ParagraphStyle("cheat", parent=S["body"], fontSize=size, leading=size * 1.25)
    bold = ParagraphStyle("cheat-b", parent=st, fontName=S["h1"].fontName)
    head = Paragraph(name, ParagraphStyle("cheat-h", parent=bold, fontSize=size + 1, leading=(size + 1) * 1.3))
    if not rows:
        return [head, Paragraph("None", st)]
    code_w = min(1.4 * inch, width * 0.32)
    t = Table([[Paragraph(escape(r["code"]), bold), Paragraph(escape(r["name"]), st)] for r in rows],
              colWidths=[code_w, width - code_w], hAlign="LEFT")
    pad = size * 0.12
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return [head, Spacer(1, 3), t]


def pdf_file(org: str, rep: dict) -> tuple[str, str, int]:
    full = FRAME_W - 12

    def render(size: float, beside: bool):
        buf = io.BytesIO()
        doc = _AuditDoc(buf, title=rep["title"], author=org)
        f: list = [_Mark(doc, "Budget cheat sheet"), PM(escape(rep["title"]), "h1")]
        if rep["draft"]:
            f.append(PM("Draft — not approved yet", "body"))
        f.append(Spacer(1, 6))
        if beside:
            w = full / 2 - 8
            t = Table([[_section("Income", rep["income"], size, w), _section("Expense", rep["expense"], size, w)]],
                      colWidths=[full / 2, full / 2])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
            f.append(t)
        else:
            f += [*_section("Income", rep["income"], size, full), Spacer(1, 12), *_section("Expense", rep["expense"], size, full)]
        doc.build(f)
        return buf, doc

    # one page: smaller text first, then side by side; a very long list runs on
    for size, beside in [(s, False) for s in (11, 10, 9)] + [(s, True) for s in (10, 9, 8)]:
        try:
            buf, doc = render(size, beside)
        except LayoutError:         # a column taller than the page
            continue
        if doc.page == 1:
            break
    else:
        buf, doc = render(10, False)
    fd, path = tempfile.mkstemp(prefix="fmpoc-cheat-", suffix=".pdf")
    os.close(fd)
    try:
        pages = _stamp_and_write(buf.getvalue(), doc, path, org)
    except Exception:
        os.unlink(path)
        raise
    return path, safe_name(f"{org}-{rep['fiscal_year']}-budget-cheat-sheet") + ".pdf", pages
