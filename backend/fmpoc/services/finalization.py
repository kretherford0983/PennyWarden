"""2.7.1 (#729): Finalize for Reporting - a Fiscal Year that is final for its reports before it is closed
(BR-FY-FINAL-001..007 in docs/implementation-notes.md).

- `finalize` / `reopen`: an Approved year whose end date has passed; reopening needs a reason.
- The lock (BR-FY-FINAL-002) is one guard on the database session (`install_guard`), so it holds for every way of
  saving (register, donations, invoices, events, payments...): just before anything is written, a change to a value that
  a report of a finalized year is made of is refused. Notes, descriptions, Entities, clear dates and attachments are not
  such values.
- `figures` is what the year looked like when it was finalized; `changes` compares those with what came after each
  reopening (BR-FY-FINAL-006).
"""
from __future__ import annotations

import datetime as dt

from sqlalchemy import event, inspect, or_, select
from sqlalchemy.orm import Session

from .. import audit
from ..errors import AppError, conflict, validation
from ..models import (BankAccount, BankAccountBalance, Budget, FiscalYear, FiscalYearFinalization, Fundraiser, FundraiserBucketLine,
                      FundraiserBudget, FundraiserClassification, FundraiserExclusion, FundraiserProceedsLine,
                      InvoicePayment, RegisterTransaction, TransactionAllocation, User, utcnow)

ONE_DAY = dt.timedelta(days=1)


# ------------------------------------------------------------------ the lock (BR-FY-FINAL-002)
def is_finalized(fy: FiscalYear | None) -> bool:
    """Finalized and not closed (a Closed year keeps its own, stricter rules)."""
    return fy is not None and fy.finalized_at is not None and fy.status != "CLOSED"


def is_final(fy: FiscalYear) -> bool:
    """Reports of the year are final: Finalized or Closed (BR-FY-FINAL-005)."""
    return fy.status == "CLOSED" or fy.finalized_at is not None


def locked_error(fy: FiscalYear, what: str = "this") -> AppError:
    return conflict("FISCAL_YEAR_FINALIZED",
                    f"{fy.display_name} is finalized for reporting, so {what} can't be changed. A Budget Manager can "
                    "choose Reopen for changes on the Fiscal Year page first.",
                    fiscal_year={"id": fy.id, "display_name": fy.display_name})


def finalized_years(db: Session, ws_id: int) -> list[FiscalYear]:
    return list(db.scalars(select(FiscalYear).where(FiscalYear.workspace_id == ws_id, FiscalYear.status != "CLOSED",
                                                    FiscalYear.finalized_at.is_not(None)).order_by(FiscalYear.start_date)))


def year_of(years: list[FiscalYear], t: RegisterTransaction) -> FiscalYear | None:
    """The finalized year a transaction belongs to: by its date, or by the budget of one of its lines."""
    ids = {a.budget.fiscal_year_id for a in t.live_allocations}
    return next((y for y in years if y.id in ids or y.start_date <= t.transaction_date <= y.end_date), None)


TXN_FIELDS = {"transaction_date": "its date", "transaction_type": "its type", "status": "its status",
              "bank_account_id": "its account", "check_number": "its check number",
              "electronic_payment": "its payment details", "payment_method": "its payment details",
              "payment_method_other": "its payment details", "payment_reference": "its payment details"}
ALLOC_FIELDS = {"amount_cents": "its amount", "budget_id": "its budget", "invoice_number": "its invoice number",
                "invoice_date": "its invoice date", "removed_at": "its lines", "transaction_id": "its lines"}
BUDGET_FIELDS = ("amount_cents", "status", "locked", "budget_type", "parent_budget_id", "parent_code", "child_code",
                 "name", "continues_budget_id", "fiscal_year_id")
BALANCE_FIELDS = ("as_of_date", "balance_cents", "retired_at")
OPENING_FIELDS = ("opening_balance_cents", "opening_balance_date", "account_opened_date", "register_enabled")
EVENT_FIELDS = ("start_date", "end_date", "archived_at", "cancelled_at", "event_type", "filter_text", "filter_regex",
                "goal_amount_cents")
LINE_LINKS = (FundraiserExclusion, FundraiserClassification, FundraiserBucketLine, FundraiserProceedsLine, InvoicePayment)
GUARDED = (RegisterTransaction, TransactionAllocation, Budget, BankAccountBalance, BankAccount, Fundraiser, FundraiserBudget,
           *LINE_LINKS)


def _both(obj, name: str) -> set:
    """The values an attribute has now and had before this save."""
    h = inspect(obj).attrs[name].history
    return {v for v in (*h.deleted, getattr(obj, name)) if v is not None}


def _changed(obj, names) -> list[str]:
    out = []
    for n in names:
        h = inspect(obj).attrs[n].history
        if h.has_changes() and not (h.deleted and h.added and (h.deleted[0] or None) == (h.added[0] or None)):
            out.append(n)
    return out


def _guard(db: Session, _ctx=None, _instances=None) -> None:
    new, gone = set(db.new), set(db.deleted)
    todo = [o for o in (*new, *db.dirty, *gone) if isinstance(o, GUARDED)]
    if not todo:
        return
    with db.no_autoflush:
        years = [y for y in db.scalars(select(FiscalYear).where(FiscalYear.finalized_at.is_not(None))) if is_finalized(y)]
        if not years:
            return
        by_id = {y.id: y for y in years}

        def on(ws: int | None, dates) -> FiscalYear | None:
            return next((y for y in years if (ws is None or y.workspace_id == ws)
                         and any(y.start_date <= d <= y.end_date for d in dates)), None)

        def of_budgets(ids) -> FiscalYear | None:
            for b in (db.get(Budget, i) for i in ids):
                if b is not None and b.fiscal_year_id in by_id:
                    return by_id[b.fiscal_year_id]
            return None

        def of_txn(t: RegisterTransaction | None, new_too: bool = True) -> FiscalYear | None:
            if t is None:
                return None
            return on(t.workspace_id, _both(t, "transaction_date")) or (
                None if t.id is None and not new_too else
                of_budgets({a.budget_id for a in t.live_allocations if a.budget_id is not None}))

        for o in todo:
            whole = o in new or o in gone
            fy, what = None, "this"
            if isinstance(o, RegisterTransaction):
                ch = [] if whole else _changed(o, TXN_FIELDS)
                if o in new:
                    fy = on(o.workspace_id, {o.transaction_date})
                    if fy:
                        raise conflict("FISCAL_YEAR_FINALIZED",
                                       f"{fy.display_name} is finalized for reporting: no transaction dated in it can be "
                                       "added. A Budget Manager can choose Reopen for changes on the Fiscal Year page first.",
                                       fiscal_year={"id": fy.id, "display_name": fy.display_name})
                elif whole or ch:
                    fy, what = of_txn(o), f"transaction #{o.id} ({TXN_FIELDS[ch[0]]})" if ch else f"transaction #{o.id}"
            elif isinstance(o, TransactionAllocation):
                ch = [] if whole else _changed(o, ALLOC_FIELDS)
                if whole or ch:
                    t = o.transaction or (db.get(RegisterTransaction, o.transaction_id) if o.transaction_id else None)
                    fy = of_budgets(_both(o, "budget_id")) or of_txn(t)
                    if fy is not None and o in new and (t is None or t in new or not any(
                            x is not o and x not in new for x in t.allocations)):
                        raise conflict("FISCAL_YEAR_FINALIZED",
                                       f"{fy.display_name} is finalized for reporting: nothing more can be charged to its "
                                       "budgets. A Budget Manager can choose Reopen for changes on the Fiscal Year page first.",
                                       fiscal_year={"id": fy.id, "display_name": fy.display_name})
                    n = f"transaction #{t.id}" if t is not None and t.id and t not in new else "a transaction"
                    what = f"{n} ({ALLOC_FIELDS[ch[0]] if ch else 'its lines'})"
            elif isinstance(o, Budget):
                if whole or _changed(o, BUDGET_FIELDS):
                    fy = next((by_id[i] for i in _both(o, "fiscal_year_id") if i in by_id), None)
                    what = "its budgets"
            elif isinstance(o, BankAccountBalance):
                if whole or _changed(o, BALANCE_FIELDS):
                    fy, what = on(o.workspace_id, _both(o, "as_of_date")), "an account balance dated in it"
            elif isinstance(o, BankAccount):
                if whole or _changed(o, OPENING_FIELDS):
                    first = [d for n in ("opening_balance_date", "account_opened_date") for d in _both(o, n)]
                    fy = next((y for y in years if y.workspace_id == o.workspace_id
                               and any(d <= y.end_date for d in first)), None)
                    what = "the opening balance of an account that it reports"
            elif isinstance(o, Fundraiser):
                if whole or _changed(o, EVENT_FIELDS):
                    fy, what = on(o.workspace_id, _both(o, "end_date")), "the figures of an event that ended in it"
            elif isinstance(o, FundraiserBudget):
                fy = by_id.get(o.fiscal_year_id) if whole else None
                what = "the budgets of its events"
            elif whole or inspect(o).modified:
                a = db.get(TransactionAllocation, o.allocation_id)
                fy = (of_budgets({a.budget_id}) or of_txn(a.transaction)) if a is not None else None
                what = ("which invoice its deposits pay" if isinstance(o, InvoicePayment) else
                        "how its transactions count for an event")
            if fy is not None:
                raise locked_error(fy, what)


def install_guard(session_factory) -> None:
    """BR-FY-FINAL-002, for every session of this factory."""
    event.listen(session_factory, "before_flush", _guard)


# ------------------------------------------------------------------ figures of the year
def _points(fy: FiscalYear) -> list[dt.date]:
    from .common import quarters
    return [fy.start_date - ONE_DAY, *[e for _n, _s, e in quarters(fy)]]


def figures(db: Session, ctx, fy: FiscalYear) -> dict:
    """Everything the year's reports are made of, as plain values: its transactions (dated in it or charged to its
    budgets; Deleted ones too, so a deletion can be told apart), budgets, account balances and events."""
    from . import bank_accounts as bank
    from . import fundraisers as fsvc
    from .common import budget_label
    from .period_report import _balance, _fr_totals
    accts = {a.id: a for a in db.scalars(select(BankAccount).where(BankAccount.workspace_id == fy.workspace_id))}
    budgets = {b.id: b for b in db.scalars(select(Budget).where(Budget.fiscal_year_id == fy.id))}
    labels: dict[int, str] = {}

    def label(b: Budget) -> str:
        if b.id not in labels:
            p = db.get(Budget, b.parent_budget_id) if b.parent_budget_id else None
            simple = b.is_other and p is not None and not any(
                k.parent_budget_id == p.id and not k.is_other and k.status != "DELETED" for k in
                db.scalars(select(Budget).where(Budget.parent_budget_id == p.id)))
            own = budget_label(p, None) if simple else budget_label(b, p)
            y = db.get(FiscalYear, b.fiscal_year_id)
            labels[b.id] = own if b.fiscal_year_id == fy.id else f"{y.display_name} {own}"
        return labels[b.id]

    in_year = select(TransactionAllocation.transaction_id).join(Budget, Budget.id == TransactionAllocation.budget_id).where(
        Budget.fiscal_year_id == fy.id, TransactionAllocation.removed_at.is_(None))
    txns = {}
    for t in db.scalars(select(RegisterTransaction).where(
            RegisterTransaction.workspace_id == fy.workspace_id,
            or_(RegisterTransaction.transaction_date.between(fy.start_date, fy.end_date), RegisterTransaction.id.in_(in_year)))
            .order_by(RegisterTransaction.transaction_date, RegisterTransaction.id)):
        live = t.live_allocations
        txns[str(t.id)] = {
            "date": t.transaction_date.isoformat(), "type": t.transaction_type, "status": t.status,
            "account": accts[t.bank_account_id].account_name, "check": t.check_number,
            "payment": [bool(t.electronic_payment), t.payment_method, t.payment_method_other, t.payment_reference],
            "title": (t.parent_entity.display_name if t.parent_entity else None)
            or next((a.description for a in live if a.description), None) or "—",
            "total": t.total_cents,
            "lines": [{"budget_id": a.budget_id, "budget": label(a.budget), "amount": a.amount_cents, "zero": bool(a.budget.is_budget_zero),
                       "invoice": a.invoice_number, "invoice_date": a.invoice_date.isoformat() if a.invoice_date else None}
                      for a in sorted(live, key=lambda a: a.id)]}
    points = _points(fy)
    events = {}
    if fsvc.module_enabled(db, fy.workspace_id):
        for f in db.scalars(select(Fundraiser).where(
                Fundraiser.workspace_id == fy.workspace_id, Fundraiser.archived_at.is_(None), Fundraiser.cancelled_at.is_(None),
                Fundraiser.end_date.between(fy.start_date, fy.end_date))):
            rows, _skipped = fsvc._lines(db, f)
            tot = _fr_totals([r for r in rows if r["t"].transaction_date <= fy.end_date])
            events[str(f.id)] = {"name": f.name, "end": f.end_date.isoformat(), **tot}
    return {
        "transactions": txns,
        "budgets": {str(b.id): {"label": label(b), "type": b.budget_type, "amount": b.amount_cents, "status": b.status}
                    for b in budgets.values() if not b.is_budget_zero and not b.is_other},
        "accounts": {str(a.id): {"name": f"{a.account_name} ({bank.masked(a)})", "register": a.register_enabled,
                                 "opening": a.opening_balance_cents if a.register_enabled else None,
                                 "points": {d.isoformat(): _balance(db, a, d) for d in points}} for a in accts.values()},
        "events": events}


# ------------------------------------------------------------------ what changed (BR-FY-FINAL-006)
def _m(c: int | None) -> str:
    if c is None:
        return "—"
    return f"-${abs(c) / 100:,.2f}" if c < 0 else f"${c / 100:,.2f}"


def _lines_text(t: dict) -> str:
    return "; ".join(f"{x['budget']} {_m(x['amount'])}" for x in t["lines"]) or "—"


def _effect(t: dict | None) -> int:
    if t is None or t["status"] != "ACTIVE":
        return 0
    return t["total"] if t["type"] == "DEPOSIT" else -t["total"]


def _pay(t: dict) -> str:
    e, method, other, ref = t["payment"]
    return "Not electronic" if not e else " ".join(x for x in (other or (method or "").replace("_", " ").title(), ref) if x)


def _txn_item(tid: str, b: dict | None, a: dict | None) -> dict | None:
    if b == a or (b is None and a["status"] == "DELETED"):
        return None
    cur = a or b
    details = []
    if b is None:
        word = "Added" if a["status"] == "ACTIVE" else "Added, then voided"
        details.append(f"{a['type'].title()} {_m(a['total'])}: {_lines_text(a)}")
    elif a is None:
        word = "Moved out of the year"
        details.append(f"Was {b['type'].lower()} {_m(b['total'])}: {_lines_text(b)}")
    else:
        word = "Changed"
        if b["status"] != a["status"]:
            word = {"VOID": "Voided", "DELETED": "Deleted"}.get(a["status"], "Changed")
            details.append(f"Was {b['type'].lower()} {_m(b['total'])}")
        if word != "Deleted":
            for key, name, show in (("date", "Date", str), ("type", "Type", str.title), ("total", "Amount", _m),
                                    ("check", "Check number", lambda v: v or "none")):
                if b[key] != a[key]:
                    details.append(f"{name}: {show(b[key])} to {show(a[key])}")
            if b["payment"] != a["payment"]:
                details.append(f"Payment: {_pay(b)} to {_pay(a)}")
            ids = [[x["budget_id"] for x in t["lines"]] for t in (b, a)]
            amounts = [[x["amount"] for x in t["lines"]] for t in (b, a)]
            if ids[0] != ids[1] or (amounts[0] != amounts[1] and len(ids[0]) > 1):
                details.append(f"Budget: {_lines_text(b)} to {_lines_text(a)}")
            inv = [[(x["invoice"], x["invoice_date"]) for x in t["lines"] if x["invoice"] or x["invoice_date"]] for t in (b, a)]
            if inv[0] != inv[1]:
                text = [", ".join(" ".join(v for v in i if v) for i in one) or "none" for one in inv]
                details.append(f"Invoice: {text[0]} to {text[1]}")
        if not details:          # only a name that no longer reads the same (an Entity or budget was renamed)
            return None
    dates = sorted({x["date"] for x in (b, a) if x is not None})
    return {"kind": "TRANSACTION", "ref": f"#{tid}", "date": cur["date"], "title": cur["title"], "account": cur["account"],
            "change": word, "details": details, "effect": _effect(a) - _effect(b), "from": dates[0]}


def _diff(before: dict, after: dict, cutoff: str | None) -> list[dict]:
    """The differences between two states of the year; with a cutoff, those dated on or before it."""
    out = []
    bt, at = before["transactions"], after["transactions"]
    for tid in sorted({*bt, *at}, key=int):
        item = _txn_item(tid, bt.get(tid), at.get(tid))
        if item is not None and (cutoff is None or item["from"] <= cutoff):
            out.append(item)
    out.sort(key=lambda i: (i["date"], int(i["ref"][1:])))

    def add(kind: str, title: str, change: str, detail: str, effect: int | None = None) -> None:
        out.append({"kind": kind, "ref": "", "date": None, "title": title, "account": None, "change": change,
                    "details": [detail], "effect": effect})

    for bid in sorted({*before["budgets"], *after["budgets"]}, key=int):
        b, a = before["budgets"].get(bid), after["budgets"].get(bid)
        if b is None:
            if a["status"] != "DELETED":
                add("BUDGET", a["label"], "Added", f"Budgeted {_m(a['amount'])}")
        elif a != b:
            parts = [f"Name: {b['label']} to {a['label']}"] if a and a["label"] != b["label"] else []
            parts += [f"Budgeted: {_m(b['amount'])} to {_m(a['amount'])}"] if a and a["amount"] != b["amount"] else []
            if a and a["status"] != b["status"]:
                parts.append(f"Status: {b['status'].title()} to {a['status'].title()}")
            add("BUDGET", (a or b)["label"], "Changed", "; ".join(parts) or "Removed")
    for aid in sorted({*before["accounts"], *after["accounts"]}, key=int):
        b, a = before["accounts"].get(aid), after["accounts"].get(aid)
        if a is None:
            continue
        b = b or {"register": a["register"], "opening": None, "points": {}}
        if a["register"]:
            if b["opening"] != a["opening"]:
                add("BALANCE", a["name"], "Changed", f"Opening balance: {_m(b['opening'])} to {_m(a['opening'])}")
            continue
        parts = [f"Balance on {d}: {_m(b['points'].get(d))} to {_m(v)}" for d, v in a["points"].items()
                 if b["points"].get(d) != v and (cutoff is None or d <= cutoff)]
        if parts:
            ends = [d for d in a["points"] if cutoff is None or d <= cutoff]      # its effect on the closing cash
            effect = (a["points"][ends[-1]] or 0) - (b["points"].get(ends[-1]) or 0) if ends else None
            add("BALANCE", a["name"], "Changed", "; ".join(parts), effect)
    for fid in sorted({*before["events"], *after["events"]}, key=int):
        b, a = before["events"].get(fid), after["events"].get(fid)
        if cutoff is not None and min(x["end"] for x in (b, a) if x) > cutoff:
            continue
        if b is None or a is None:
            x = b or a
            add("EVENT", x["name"], "Added" if b is None else "Removed", f"Gross {_m(x['gross'])}, net {_m(x['net'])}")
        elif (b["gross"], b["net"]) != (a["gross"], a["net"]):
            add("EVENT", a["name"], "Changed", f"Gross {_m(b['gross'])} to {_m(a['gross'])}; net {_m(b['net'])} to {_m(a['net'])}")
    return out


def _totals(f: dict, start: str, end: str) -> dict:
    """Money in / out of the register accounts and total cash, as the Quarterly / Annual report counts them."""
    money = {"DEPOSIT": 0, "WITHDRAWAL": 0}
    for t in f["transactions"].values():
        if t["status"] == "ACTIVE" and start <= t["date"] <= end:
            money[t["type"]] += sum(x["amount"] for x in t["lines"] if not x["zero"])
    return {"in": money["DEPOSIT"], "out": money["WITHDRAWAL"], "net": money["DEPOSIT"] - money["WITHDRAWAL"],
            "cash": sum(a["points"].get(end) or 0 for a in f["accounts"].values())}


def _day(d: dt.datetime) -> str:
    """The day of a stored (UTC) time where the app runs, for reports that print a date only."""
    return d.replace(tzinfo=dt.timezone.utc).astimezone().date().isoformat()


def rows_of(db: Session, fy: FiscalYear) -> list[FiscalYearFinalization]:
    return list(db.scalars(select(FiscalYearFinalization).where(FiscalYearFinalization.fiscal_year_id == fy.id)
                           .order_by(FiscalYearFinalization.id)))


def _names(db: Session, rows) -> dict[int, str]:
    ids = {i for r in rows for i in (r.finalized_by_user_id, r.reopened_by_user_id) if i}
    return {u.id: u.display_name or u.username for u in db.scalars(select(User).where(User.id.in_(ids or {-1})))}


def changes(db: Session, ctx, fy: FiscalYear, start: dt.date | None = None, end: dt.date | None = None) -> dict | None:
    """BR-FY-FINAL-006: what changed since the year was first finalized, one group per reopening. None when no figure
    changed. `start` / `end` = a report's period: only changes dated on or before its end, and totals of that period."""
    rows = rows_of(db, fy)
    if not rows or all(r.reopened_at is None for r in rows):
        return None
    last = rows[-1].figures if rows[-1].reopened_at is None else figures(db, ctx, fy)
    states = [r.figures for r in rows] + ([last] if rows[-1].reopened_at is not None else [])
    cutoff = end.isoformat() if end else None
    names = _names(db, rows)
    groups = []
    for i, r in enumerate(rows):
        if r.reopened_at is None:
            continue
        items = _diff(states[i], states[i + 1], cutoff)
        if items:
            again = rows[i + 1].finalized_at if i + 1 < len(rows) else None
            groups.append({"reopened_at": r.reopened_at.isoformat(), "reopened_on": _day(r.reopened_at),
                           "finalized_again_on": _day(again) if again else None, "reopened_by": names.get(r.reopened_by_user_id),
                           "reason": r.reopen_reason, "finalized_again_at": again.isoformat() if again else None,
                           "items": items})
    if not groups:
        return None
    s, e = (start or fy.start_date).isoformat(), (end or fy.end_date).isoformat()
    return {"first_finalized_at": rows[0].finalized_at.isoformat(), "first_finalized_on": _day(rows[0].finalized_at), "groups": groups,
            "count": sum(len(g["items"]) for g in groups),
            "before": _totals(states[0], s, e), "after": _totals(last, s, e)}


def total_rows(c: dict, period: str, end: str) -> list[list[str]]:
    """[figure, as first finalized, now, difference] for the reports; `period` e.g. "the year"."""
    return [[name, _m(c["before"][k]), _m(c["after"][k]), ("+" if c["after"][k] > c["before"][k] else "") + _m(c["after"][k] - c["before"][k])]
            for k, name in (("in", f"Money in, {period}"), ("out", f"Money out, {period}"), ("net", f"Net, {period}"),
                            ("cash", f"Total cash at {end}"))]


def item_texts(i: dict) -> tuple[str, str, str]:
    """(what, change, effect on cash) of one change, for the reports."""
    what = f"Transaction {i['ref']}, {i['date']}, {i['title']}" if i["kind"] == "TRANSACTION" else \
        {"BUDGET": "Budget ", "BALANCE": "Account ", "EVENT": "Event "}[i["kind"]] + i["title"]
    effect = "" if i["effect"] is None else ("+" if i["effect"] > 0 else "") + _m(i["effect"])
    return what, f"{i['change']}. " + "; ".join(i["details"]), effect


# ------------------------------------------------------------------ finalize / reopen
def check(db: Session, fy: FiscalYear, today: dt.date) -> dict:
    """BR-FY-FINAL-001: what stops finalizing, and what to confirm."""
    from . import bank_accounts as bank
    from .fiscal_years import closure_check
    blockers, warnings = [], []
    if fy.status == "CLOSED":
        return {"can_finalize": False, "blockers": [{"code": "ALREADY_CLOSED", "message": "The Fiscal Year is closed."}],
                "warnings": []}
    if fy.finalized_at is not None:
        return {"can_finalize": False, "blockers": [{"code": "ALREADY_FINALIZED", "message": "The Fiscal Year is already finalized."}],
                "warnings": []}
    if fy.status != "APPROVED":
        blockers.append({"code": "NOT_APPROVED", "message": "The Fiscal Year must be approved first."})
    if today <= fy.end_date:
        blockers.append({"code": "NOT_ENDED", "message": f"The Fiscal Year ends on {fy.end_date}; it can be finalized from the next day."})
    c = closure_check(db, fy)
    found = {x["code"]: x for x in (*c["blockers"], *c["warnings"])}
    blockers += [found[k] for k in ("UNLOCKED_BUDGETS", "INVALID_ALLOCATIONS") if k in found]
    if "UNCLEARED_TRANSACTIONS" in found:
        n = len(found["UNCLEARED_TRANSACTIONS"]["transaction_ids"])
        warnings.append({"code": "UNCLEARED_TRANSACTIONS", "message": f"{n} transaction(s) haven't cleared the bank yet. "
                         "Their clear dates can still be entered after finalizing."})
    if "UNRESOLVED_REVIEWS" in found:
        warnings.append({"code": "UNRESOLVED_REVIEWS", "message": f"{len(found['UNRESOLVED_REVIEWS']['review_ids'])} Fiscal Year "
                         "review item(s) are open. They can still be confirmed after finalizing, but moving one to another "
                         "budget needs a reopening."})
    missing = []
    for a in db.scalars(select(BankAccount).where(BankAccount.workspace_id == fy.workspace_id, BankAccount.register_enabled.is_(False))):
        if (a.closed_date and a.closed_date <= fy.end_date) or (a.account_opened_date and a.account_opened_date > fy.end_date):
            continue
        if db.scalar(select(BankAccountBalance.id).where(BankAccountBalance.bank_account_id == a.id, BankAccountBalance.retired_at.is_(None),
                                                         BankAccountBalance.as_of_date == fy.end_date).limit(1)) is None:
            missing.append(f"{a.account_name} ({bank.masked(a)})")
    if missing:
        warnings.append({"code": "NO_YEAR_END_BALANCE", "message": f"No balance dated {fy.end_date} for {', '.join(missing)}. The "
                         "reports use the latest earlier balance, and one dated in the year can't be entered after finalizing."})
    return {"can_finalize": not blockers, "blockers": blockers, "warnings": warnings}


def _record(db: Session, ctx, fy: FiscalYear) -> FiscalYearFinalization:
    now = utcnow()
    fy.finalized_at, fy.finalized_by_user_id = now, ctx.user.id
    r = FiscalYearFinalization(workspace_id=fy.workspace_id, fiscal_year_id=fy.id, finalized_at=now,
                               finalized_by_user_id=ctx.user.id, figures=figures(db, ctx, fy))
    db.add(r)
    db.flush()
    return r


def finalize(db: Session, ctx, fy: FiscalYear, confirm: bool, today: dt.date) -> FiscalYear:
    from .fiscal_years import snapshot
    c = check(db, fy, today)
    if not c["can_finalize"]:
        raise AppError(409, "FINALIZE_BLOCKED", "The Fiscal Year cannot be finalized.", blockers=c["blockers"], warnings=c["warnings"])
    if not confirm:
        raise AppError(409, "CONFIRMATION_REQUIRED", "Confirm that the Fiscal Year is complete for its reports.",
                       warnings=[{"code": "FINALIZE", "message": "Transactions of the year will be locked.", "details": {}}, *c["warnings"]])
    before = snapshot(fy)
    _record(db, ctx, fy)
    audit.record(db, ctx, "FISCAL_YEAR_FINALIZED", "fiscal_year", fy.id, before,
                 {**snapshot(fy), "acknowledged_warnings": [w["code"] for w in c["warnings"]]})
    return fy


def reopen(db: Session, ctx, fy: FiscalYear, reason: str | None) -> FiscalYear:
    """BR-FY-FINAL-004."""
    from .fiscal_years import snapshot
    if fy.status == "CLOSED":
        raise conflict("FISCAL_YEAR_CLOSED", f"{fy.display_name} is closed and cannot be reopened.")
    if fy.finalized_at is None:
        raise conflict("INVALID_STATE", f"{fy.display_name} is not finalized.")
    reason = (reason or "").strip()
    if not reason:
        raise validation("Say why the Fiscal Year is reopened.", "reason")
    before = snapshot(fy)
    r = rows_of(db, fy)[-1]
    r.reopened_at, r.reopened_by_user_id, r.reopen_reason = utcnow(), ctx.user.id, reason
    fy.finalized_at = fy.finalized_by_user_id = None
    db.flush()
    audit.record(db, ctx, "FISCAL_YEAR_REOPENED", "fiscal_year", fy.id, before, {**snapshot(fy), "reason": reason})
    return fy


def on_close(db: Session, ctx, fy: FiscalYear) -> None:
    """BR-FY-FINAL-007: a year that was finalized, reopened and then closed is final again; its figures are kept."""
    if fy.finalized_at is None and rows_of(db, fy):
        _record(db, ctx, fy)


def detail(db: Session, ctx, fy: FiscalYear, today: dt.date) -> dict:
    """For the Fiscal Year page."""
    rows = rows_of(db, fy)
    names = _names(db, rows)
    return {"check": check(db, fy, today) if fy.status == "APPROVED" and fy.finalized_at is None else None,
            "history": [{"id": r.id, "finalized_at": r.finalized_at.isoformat(), "finalized_by": names.get(r.finalized_by_user_id),
                         "reopened_at": r.reopened_at.isoformat() if r.reopened_at else None,
                         "reopened_by": names.get(r.reopened_by_user_id), "reason": r.reopen_reason} for r in rows],
            "changes": changes(db, ctx, fy)}
