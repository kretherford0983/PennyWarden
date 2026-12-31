"""v1.6.3 CR-036: reminders and notifications (plan: project doc claude/freedger-plan-1.6.md).

- PERSONAL reminders: created by Budget Managers and Register Users; private to their owner.
- ORGANIZATION reminders: created/edited/deleted by Budget Managers; resolved or reopened by Budget Managers and
  Register Users; Budget Users and Auditors see the due, unresolved ones read-only. Administrators: none.
- One-time, date only (the server's local date). A reminder becomes a notification on its show date
  (due date - notify_days_before) and stays until someone resolves it, with an optional note.
- It can be edited or deleted only before its show date; afterwards it must be resolved (and can be reopened).
- Everything is audited.

1.6.7 - recurring ORGANIZATION reminders: "every N days / weeks / months / years", optionally until a date.
- Each occurrence is its own reminder with its own resolution note. Resolving one creates the next, due one
  interval after the *scheduled* due date (not the day it was resolved), unless "stop repeating" is chosen or the
  next due date would fall after the end date.
- Reopening a resolved occurrence removes the next one it created (it comes back when resolved again); that is
  refused once the next one has itself been resolved.
- Personal reminders do not repeat.

2.4.0 (#551) - tasks: every reminder has an objective task (last, named by its title) and optional steps in front
of it (services/reminder_tasks.py has the rules). Resolving ticks the objective, reopening unticks it; with steps still
open a note is required. Steps stay editable while the reminder is shown.
"""
from __future__ import annotations

import calendar
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import audit
from ..errors import AppError, forbidden, not_found, validation
from ..models import Attachment, BankAccount, Budget, FiscalYear, Reminder, User, utcnow
from . import bank_accounts as bank
from . import reminder_tasks as tasks_svc
from .common import budget_label

LINKS = {"FISCAL_YEAR": FiscalYear, "BUDGET": Budget, "BANK_ACCOUNT": BankAccount}


def today() -> dt.date:
    return dt.date.today()


def show_date(r: Reminder) -> dt.date:
    return r.due_date - dt.timedelta(days=r.notify_days_before or 0)


def is_due(r: Reminder, day: dt.date | None = None) -> bool:
    return show_date(r) <= (day or today())


def soon_months(ctx) -> int:
    return int(getattr(ctx.user, "reminder_soon_months", 0) or 0)


def is_soon(r: Reminder, months: int, day: dt.date | None = None) -> bool:
    """BR-REM-SOON-002 (#641): not yet Due, and its show date is within `months` months of today - counted back from
    the show date with month ends clamped (show 2027-03-31, 1 month -> from 2027-02-28). 0 months = never."""
    if months <= 0 or r.resolved_at is not None or is_due(r, day):
        return False
    return add_interval(show_date(r), "MONTH", -months) <= (day or today())


UNIT_WORDS = {"DAY": "day", "WEEK": "week", "MONTH": "month", "YEAR": "year"}


def add_interval(anchor: dt.date, unit: str, n: int) -> dt.date:
    """anchor + n units. Months and years keep the anchor's day, clamped to the month's length (31 Jan -> 28 Feb)."""
    if unit == "DAY":
        return anchor + dt.timedelta(days=n)
    if unit == "WEEK":
        return anchor + dt.timedelta(weeks=n)
    months = anchor.month - 1 + n * (12 if unit == "YEAR" else 1)
    year, month = anchor.year + months // 12, months % 12 + 1
    return dt.date(year, month, min(anchor.day, calendar.monthrange(year, month)[1]))


# ------------------------------------------------------------------ 2.7.0 (#642) repeat patterns
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NTH_WORDS = {1: "first", 2: "second", 3: "third", 4: "fourth", -1: "last"}
PATTERN_UNITS = ("NTH_WEEKDAY", "WEEKDAYS", "MONTH_END")


def weekdays_of(mask: int | None) -> list[int]:
    """The bitmask (Monday = 1 ... Sunday = 64) as weekday numbers (Monday = 0), in week order."""
    return [d for d in range(7) if (mask or 0) & (1 << d)]


def mask_of(days) -> int:
    return sum(1 << d for d in set(days or []))


def _month_start(d: dt.date, n: int) -> tuple[int, int]:
    months = d.month - 1 + n
    return d.year + months // 12, months % 12 + 1


def nth_weekday(year: int, month: int, nth: int, weekday: int) -> dt.date:
    """The nth (1-4) or last (-1) given weekday of a month."""
    if nth == -1:
        last = dt.date(year, month, calendar.monthrange(year, month)[1])
        return last - dt.timedelta(days=(last.weekday() - weekday) % 7)
    first = dt.date(year, month, 1)
    return first + dt.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (nth - 1))


def pattern_date(r: Reminder, anchor: dt.date, k: int) -> dt.date:
    """BR-REM-REP-001: occurrence k (0 = the first) of the series, counted from the anchor - never from an earlier,
    moved date, so nothing drifts. The anchor is the series' first pattern date."""
    unit, every = r.repeat_unit, r.repeat_every or 1
    if unit == "NTH_WEEKDAY":
        y, m = _month_start(anchor, every * k)
        return nth_weekday(y, m, r.repeat_nth or 1, (weekdays_of(r.repeat_weekdays) or [anchor.weekday()])[0])
    if unit == "MONTH_END":
        y, m = _month_start(anchor, every * k)
        return dt.date(y, m, calendar.monthrange(y, m)[1])
    if unit == "WEEKDAYS":
        days = weekdays_of(r.repeat_weekdays) or [anchor.weekday()]
        g = days.index(anchor.weekday()) + k if anchor.weekday() in days else k
        week_start = anchor - dt.timedelta(days=anchor.weekday())
        return week_start + dt.timedelta(days=7 * every * (g // len(days)) + days[g % len(days)])
    return add_interval(anchor, unit, every * k)


def first_pattern_date(r: Reminder, start: dt.date) -> dt.date:
    """The first date of the pattern on or after the date typed ("starts on"); the other units start on it."""
    if r.repeat_unit == "NTH_WEEKDAY":
        wd = (weekdays_of(r.repeat_weekdays) or [start.weekday()])[0]
        d = nth_weekday(start.year, start.month, r.repeat_nth or 1, wd)
        if d < start:
            y, m = _month_start(start, 1)
            d = nth_weekday(y, m, r.repeat_nth or 1, wd)
        return d
    if r.repeat_unit == "MONTH_END":
        return dt.date(start.year, start.month, calendar.monthrange(start.year, start.month)[1])
    if r.repeat_unit == "WEEKDAYS":
        days = weekdays_of(r.repeat_weekdays) or [start.weekday()]
        return start + dt.timedelta(days=min((d - start.weekday()) % 7 for d in days))
    return start


def weekday_move(r: Reminder, d: dt.date) -> dt.date:
    """BR-REM-REP-002: weekdays only - a Saturday or Sunday occurrence is due the Friday before (that one only)."""
    if r.repeat_weekdays_only and d.weekday() >= 5:
        return d - dt.timedelta(days=d.weekday() - 4)
    return d


def next_due(r: Reminder) -> dt.date | None:
    """Due date of the occurrence after this one, or None (does not repeat / the series has ended). 2.7.0 (#642): the
    pattern date is checked against "until"; the weekend move is applied after (BR-REM-REP-002); end after N times
    (BR-REM-REP-003)."""
    if not r.repeat_every or not r.repeat_unit:
        return None
    k = (r.repeat_index or 0) + 1
    if r.repeat_count and k >= r.repeat_count:
        return None
    try:
        nxt = pattern_date(r, r.repeat_anchor or r.due_date, k)
    except (ValueError, OverflowError):
        return None
    return None if r.repeat_until and nxt > r.repeat_until else weekday_move(r, nxt)


def _join(words: list[str]) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def repeat_label(r: Reminder) -> str | None:
    """In words, e.g. "Repeats on the fourth Friday of every month, weekdays only, 12 times"."""
    if not r.repeat_every or not r.repeat_unit:
        return None
    n, unit = r.repeat_every, r.repeat_unit
    months = "every month" if n == 1 else f"every {n} months"
    if unit == "NTH_WEEKDAY":
        day = DAY_NAMES[(weekdays_of(r.repeat_weekdays) or [0])[0]]
        text = f"Repeats on the {NTH_WORDS.get(r.repeat_nth or 1, 'first')} {day} of {months}"
    elif unit == "MONTH_END":
        text = f"Repeats on the last day of {months}"
    elif unit == "WEEKDAYS":
        days = _join([DAY_NAMES[d] for d in weekdays_of(r.repeat_weekdays)] or ["?"])
        text = f"Repeats every {days}" if n == 1 else f"Repeats every {n} weeks on {days}"
    else:
        word = UNIT_WORDS[unit]
        text = f"Repeats every {word}" if n == 1 else f"Repeats every {n} {word}s"
    if r.repeat_weekdays_only:
        text += ", weekdays only"
    if r.repeat_count:
        text += ", once" if r.repeat_count == 1 else f", {r.repeat_count} times"
    return text + (f" until {r.repeat_until.isoformat()}" if r.repeat_until else "")


def _link(db: Session, ctx, link_type: str | None, link_id: int | None) -> dict | None:
    if not link_type or link_id is None:
        return None
    obj = db.get(LINKS[link_type], link_id)
    if obj is None:
        return None
    if link_type == "FISCAL_YEAR":
        if obj.workspace_id != ctx.workspace_id:
            return None
        return {"type": link_type, "id": obj.id, "label": f"Fiscal Year {obj.display_name}", "url": f"/fiscal-years/{obj.id}"}
    if link_type == "BUDGET":
        fy = db.get(FiscalYear, obj.fiscal_year_id)
        if fy is None or fy.workspace_id != ctx.workspace_id or obj.is_budget_zero:
            return None
        parent = db.get(Budget, obj.parent_budget_id) if obj.parent_budget_id else None
        return {"type": link_type, "id": obj.id, "label": f"Budget {budget_label(obj, parent)} ({fy.display_name})", "url": "/budgets"}
    if obj.workspace_id != ctx.workspace_id:
        return None
    return {"type": link_type, "id": obj.id, "label": f"Bank account {obj.account_name} - {bank.masked(obj)}", "url": "/bank-accounts"}


def snapshot(r: Reminder) -> dict:
    return {"id": r.id, "scope": r.scope, "owner_user_id": r.owner_user_id, "title": r.title, "details": r.details,
            "due_date": r.due_date.isoformat(), "notify_days_before": r.notify_days_before, "link_type": r.link_type,
            "link_id": r.link_id, "resolved": r.resolved_at is not None, "resolution_note": r.resolution_note,
            "resolution_link_type": r.resolution_link_type, "resolution_link_id": r.resolution_link_id,   # 2.5.0 (#594)
            "web_links": list(r.web_links or []),                                                            # 2.7.0 (#625)
            "assigned_role": r.assigned_role,                                                                # 2.7.0 (#643)
            "repeat_every": r.repeat_every, "repeat_unit": r.repeat_unit,
            "repeat_until": r.repeat_until.isoformat() if r.repeat_until else None,
            "repeat_nth": r.repeat_nth, "repeat_weekdays": weekdays_of(r.repeat_weekdays) or None,   # 2.7.0 (#642)
            "repeat_count": r.repeat_count, "repeat_weekdays_only": bool(r.repeat_weekdays_only),
            "tasks": [tasks_svc.task_snapshot(t) for t in r.tasks]}


# ------------------------------------------------------------------ 2.7.0 (#643) assigned to one role
ROLE_LABEL = {"BUDGET_MANAGER": "Budget Managers", "REGISTER_USER": "Register Users", "BUDGET_USER": "Budget Users",
              "AUDITOR": "Auditors"}


def mine(ctx, r: Reminder) -> bool:
    """BR-REM-ROLE-001/002: an organization reminder is the viewer's when it's for Everyone or for a role they hold
    (roles are combinable: any one matches). Personal reminders are their owner's."""
    if r.scope == "PERSONAL":
        return r.owner_user_id == ctx.user.id
    return r.assigned_role is None or r.assigned_role in ctx.roles


def _can_resolve(ctx, r: Reminder) -> bool:
    """BR-REM-ROLE-003: Budget Managers and Register Users resolve organization reminders for Everyone or their role;
    a reminder assigned to Budget Users or Auditors is resolved by that role (their only resolve right)."""
    if r.scope == "PERSONAL":
        return r.owner_user_id == ctx.user.id
    if not mine(ctx, r):
        return False
    return ctx.has("reminder.org_resolve") or r.assigned_role in ("BUDGET_USER", "AUDITOR")


def _can_edit(ctx, r: Reminder) -> bool:
    return r.owner_user_id == ctx.user.id if r.scope == "PERSONAL" else ctx.has("reminder.org_manage")


def can_see(ctx, r: Reminder, day: dt.date | None = None) -> bool:
    if r.workspace_id != ctx.workspace_id or not ctx.has("reminder.view"):
        return False
    if r.scope == "PERSONAL":
        return r.owner_user_id == ctx.user.id
    if ctx.has("reminder.org_manage"):
        return True  # Budget Managers: every one, in every state (Due and Resolved filter Mine/others, #643)
    if r.resolved_at is not None and "AUDITOR" in ctx.roles:
        return True  # 2.7.0 (#643 decision 6): Auditors see every resolved organization reminder (oversight)
    if not mine(ctx, r):
        return False  # 2.7.0 (#643): assigned to another role
    if ctx.has("reminder.org_resolve"):  # Register Users: due and resolved, and near-term in their window (#641)
        return is_due(r, day) or is_soon(r, soon_months(ctx), day)
    # Budget Users, Auditors: due, and resolved (2.7.0, #641 decision 8) - never upcoming or scheduled
    return is_due(r, day) or r.resolved_at is not None


def out(db: Session, ctx, r: Reminder, users: dict[int, str] | None = None) -> dict:
    day = today()
    def name(uid):
        return (users or {}).get(uid) or getattr(db.get(User, uid), "username", None)

    due = is_due(r, day)
    # 2.7.0 (#641): SOON = the near-term Upcoming tab; UPCOMING = not yet in the window (shown as "Scheduled")
    state = "RESOLVED" if r.resolved_at else ("DUE" if due else ("SOON" if is_soon(r, soon_months(ctx), day) else "UPCOMING"))
    nxt = next_due(r)
    return {**snapshot(r), "state": state, "show_date": show_date(r).isoformat(),
            "repeat_label": repeat_label(r), "next_due": nxt.isoformat() if nxt else None,
            "overdue_days": max(0, (day - r.due_date).days) if state == "DUE" else 0,
            "owner": name(r.owner_user_id), "link": _link(db, ctx, r.link_type, r.link_id),
            "link_notice": follow_link(db, r)[2],                       # 2.7.0 (#626)
            "resolution_link": resolution_link(db, ctx, r.resolution_link_type, r.resolution_link_id),   # 2.5.0 (#594)
            "can_edit_resolution_link": r.resolved_at is not None and _can_resolve(ctx, r),
            "resolved_at": r.resolved_at.isoformat() + "Z" if r.resolved_at else None,
            "resolved_by": name(r.resolved_by_user_id) if r.resolved_by_user_id else None,
            "can_resolve": state == "DUE" and _can_resolve(ctx, r),
            "can_reopen": state == "RESOLVED" and _can_resolve(ctx, r),
            "can_edit": state in ("UPCOMING", "SOON") and _can_edit(ctx, r),
            # 2.4.0 (#551): the checklist; ticking while shown, task edits until resolved
            "tasks": tasks_svc.tasks_out(db, ctx, r, name),
            "steps": len(tasks_svc.steps(r)),
            "steps_done": sum(1 for t in tasks_svc.steps(r) if t.done_at is not None),
            "can_tick": state == "DUE" and _can_resolve(ctx, r),
            "can_untick": state in ("DUE", "RESOLVED") and _can_resolve(ctx, r),
            "can_edit_tasks": state != "RESOLVED" and _can_edit(ctx, r),
            # 2.7.0 (#627): Details, the link and web links stay editable while Due and after resolving
            "can_edit_details": state in ("DUE", "RESOLVED") and _can_edit(ctx, r),
            "next_occurrence": _next_brief(db, r) if state == "RESOLVED" and _can_edit(ctx, r) else None,
            # 2.7.0 (#628): what was done - added when resolving or later, by whoever may resolve it
            "attachments": attachments_out(db, ctx, r),
            "can_attach": state == "RESOLVED" and _can_resolve(ctx, r),
            # 2.7.0 (#643): who it's for, and whether it's the viewer's (else listed under "Assigned to others")
            "assigned_label": ROLE_LABEL.get(r.assigned_role) if r.assigned_role else None, "mine": mine(ctx, r)}


def _visible(db: Session, ctx) -> list[Reminder]:
    day = today()
    q = select(Reminder).where(Reminder.workspace_id == ctx.workspace_id).order_by(Reminder.due_date, Reminder.id)
    return [r for r in db.scalars(q) if can_see(ctx, r, day)]


# ------------------------------------------------------------------ 2.7.0 (#644) the Resolved date filter
RESOLVED_RANGES = ("3m", "6m", "9m", "fy_this", "fy_last", "fy_2", "all")


def resolved_ranges(db: Session, ctx) -> list[dict]:
    """BR-REM-RES-001/002: Last 3/6/9 months (back from today, month ends clamped), this, last and the year before's
    Fiscal Year (by the organization's Fiscal Years; hidden when that year isn't in the app), and All."""
    day = today()
    out_ = [{"key": f"{n}m", "label": f"Last {n} months", "from": add_interval(day, "MONTH", -n).isoformat(),
             "to": day.isoformat()} for n in (3, 6, 9)]
    fys = list(db.scalars(select(FiscalYear).where(FiscalYear.workspace_id == ctx.workspace_id)
                          .order_by(FiscalYear.start_date.desc())))
    cur = next((i for i, f in enumerate(fys) if f.start_date <= day <= f.end_date), None)
    if cur is not None:
        for k, (key, word) in enumerate((("fy_this", "This year"), ("fy_last", "Last year"), ("fy_2", "2 years ago"))):
            if cur + k < len(fys):
                f = fys[cur + k]
                out_.append({"key": key, "label": f"{word} ({f.display_name})", "from": f.start_date.isoformat(),
                             "to": f.end_date.isoformat()})
    out_.append({"key": "all", "label": "All", "from": None, "to": None})
    return out_


def _resolved_local_date(r: Reminder) -> dt.date:
    return r.resolved_at.replace(tzinfo=dt.timezone.utc).astimezone().date()   # the server's local date (CR-036)


def listing(db: Session, ctx, view: str, rng: str = "3m", who: str = "mine") -> list[dict]:
    users = {u.id: u.username for u in db.scalars(select(User).where(User.workspace_id == ctx.workspace_id))}
    rows = _visible(db, ctx)
    # 2.7.0 (#643, BR-REM-ROLE-004): Due and Resolved show the viewer's own by default; Budget Managers can switch to
    # those assigned to other roles or all. (Upcoming/Scheduled list everything they may see, as before.)
    if view == "due" or (view == "resolved" and ctx.has("reminder.org_manage")):
        if who == "mine" or not ctx.has("reminder.org_manage"):
            rows = [r for r in rows if mine(ctx, r)]
        elif who == "others":
            rows = [r for r in rows if not mine(ctx, r)]
    if view == "resolved" and rng != "all":       # 2.7.0 (#644): filtered here, so old ones aren't all sent
        win = next((x for x in resolved_ranges(db, ctx) if x["key"] == rng), None)
        if win is None:
            raise validation("That Fiscal Year isn't in PennyWarden.", "range")
        lo, hi = dt.date.fromisoformat(win["from"]), dt.date.fromisoformat(win["to"])
        rows = [r for r in rows if r.resolved_at is not None and lo <= _resolved_local_date(r) <= hi]
    items = [out(db, ctx, r, users) for r in rows]
    # 2.7.0 (#641): soon = the near-term Upcoming tab (empty at 0 months); upcoming = Scheduled
    want = {"due": "DUE", "soon": "SOON", "upcoming": "UPCOMING", "resolved": "RESOLVED"}[view]
    items = [i for i in items if i["state"] == want]
    if view == "resolved":
        items.sort(key=lambda i: i["resolved_at"], reverse=True)
    return items


def due_count(db: Session, ctx) -> int:
    day = today()   # 2.7.0 (#643): the bell counts the viewer's own (Everyone or their role)
    return sum(1 for r in _visible(db, ctx) if r.resolved_at is None and is_due(r, day) and mine(ctx, r))


def get(db: Session, ctx, rid: int) -> Reminder:
    r = db.get(Reminder, rid)
    if r is None or not can_see(ctx, r):
        raise not_found("Reminder")
    return r


# ------------------------------------------------------------------ 2.7.0 (#625) web links
WEB_SCHEMES = ("http", "https")


def clean_web_links(items) -> list[dict]:
    """BR-REM-LINK-002: label (1-80) + an http/https URL with a host (up to 2,000 characters), at most 10. Anything
    else (javascript:, data:, file:, mailto:...) is refused, so a stored link can never run script."""
    from urllib.parse import urlsplit
    out_ = []
    for i, it in enumerate(items):
        label, url = it.label.strip(), it.url.strip()
        try:
            u = urlsplit(url)
            ok = u.scheme.lower() in WEB_SCHEMES and bool(u.hostname) and not any(c.isspace() for c in url)
        except ValueError:
            ok = False
        if not ok:
            raise validation(f"Link {i + 1}: enter a web address starting with https:// or http://.", "web_links")
        if not label:
            raise validation(f"Link {i + 1}: enter a label.", "web_links")
        out_.append({"label": label, "url": url})
    return out_


def _check_pattern(body) -> tuple:
    """2.7.0 (#642): the new pattern fields are valid for the unit chosen. Returns (nth, weekday mask, weekdays only)."""
    unit = body.repeat_unit if body.repeat_every else None
    days = sorted(set(body.repeat_weekdays or []))
    if unit is None:
        if body.repeat_count or body.repeat_weekdays_only or body.repeat_nth or days:
            raise validation("These repeat options need a repeat pattern.", "repeat_unit")
        return None, None, False
    if body.repeat_count and body.repeat_until:
        raise validation("Choose an end date or a number of times, not both.", "repeat_count")
    if unit == "NTH_WEEKDAY":
        if body.repeat_nth is None or len(days) != 1:
            raise validation("Choose which week (first to fourth, or last) and one weekday.", "repeat_nth")
        nth, mask = body.repeat_nth, mask_of(days)
    elif unit == "WEEKDAYS":
        if not days:
            raise validation("Choose at least one weekday.", "repeat_weekdays")
        if body.repeat_weekdays_only and any(d >= 5 for d in days):
            raise validation("Weekdays only can't be combined with Saturday or Sunday.", "repeat_weekdays_only")
        nth, mask = None, mask_of(days)
    else:
        if body.repeat_nth is not None or days:
            raise validation("A week or weekdays only go with the nth-weekday and weekdays patterns.", "repeat_unit")
        nth, mask = None, None
    if unit in PATTERN_UNITS and body.repeat_every > 120:
        raise validation("Repeat every 1 to 120.", "repeat_every")
    return nth, mask, bool(body.repeat_weekdays_only)


def _apply(db: Session, ctx, r: Reminder, body) -> None:
    if (body.link_type is None) != (body.link_id is None):
        raise validation("Choose both what the reminder links to and the item, or neither.", "link_id")
    if body.link_type and _link(db, ctx, body.link_type, body.link_id) is None:
        raise validation("The linked item was not found.", "link_id")
    if (body.repeat_every is None) != (body.repeat_unit is None):
        raise validation("Choose both how often the reminder repeats and the unit, or neither.", "repeat_every")
    if body.repeat_every and r.scope != "ORGANIZATION":
        raise validation("Only organization reminders can repeat.", "repeat_every")
    if body.repeat_until and not body.repeat_every:
        raise validation("An end date needs a repeat interval.", "repeat_until")
    if body.repeat_until and body.repeat_until < body.due_date:
        raise validation("The end date cannot be before the due date.", "repeat_until")
    pattern = _check_pattern(body)                       # 2.7.0 (#642)
    # keep the series' anchor while only the text changes; a new due date or interval starts the count again
    same_schedule = (r.repeat_anchor is not None and r.due_date == body.due_date
                     and r.repeat_every == body.repeat_every and r.repeat_unit == body.repeat_unit
                     and (r.repeat_nth, r.repeat_weekdays, bool(r.repeat_weekdays_only)) == pattern)
    r.title, r.details = body.title, body.details or None
    r.due_date, r.notify_days_before = body.due_date, body.notify_days_before
    r.repeat_every, r.repeat_unit, r.repeat_until = body.repeat_every, body.repeat_unit, body.repeat_until
    r.repeat_nth, r.repeat_weekdays, r.repeat_weekdays_only = pattern
    r.repeat_count = body.repeat_count if body.repeat_every else None
    if not body.repeat_every:
        r.repeat_anchor, r.repeat_index = None, 0
    elif not same_schedule:
        # 2.7.0 (#642): the series starts on the pattern's first date on or after the date typed; that occurrence
        # moves off a weekend too (weekdays only) - the anchor keeps the pattern date
        first = first_pattern_date(r, body.due_date)
        r.repeat_anchor, r.repeat_index = first, 0
        r.due_date = weekday_move(r, first)
    r.link_type, r.link_id = body.link_type, body.link_id
    r.assigned_role = body.assigned_role if r.scope == "ORGANIZATION" else None   # 2.7.0 (#643): None = Everyone
    if body.web_links is not None:                       # 2.7.0 (#625)
        r.web_links = clean_web_links(body.web_links) or None
    # 2.4.0 (#551): the objective follows the title; steps / objective omitted = left as they are
    if body.tasks is not None or body.objective is not None:
        tasks_svc.set_tasks(db, r, ctx, body.tasks if body.tasks is not None else _steps_in(r), body.objective)
    tasks_svc.objective(r)
    r.updated_by_user_id = ctx.user.id


def create(db: Session, ctx, body) -> Reminder:
    ctx.require("reminder.org_manage" if body.scope == "ORGANIZATION" else "reminder.personal")
    r = Reminder(workspace_id=ctx.workspace_id, scope=body.scope, owner_user_id=ctx.user.id)
    _apply(db, ctx, r, body)
    db.add(r)
    db.flush()
    audit.record(db, ctx, "REMINDER_CREATED", "reminder", r.id, None, snapshot(r))
    return r


def _editable(ctx, r: Reminder) -> None:
    if not _can_edit(ctx, r):
        raise forbidden()
    if r.resolved_at is not None or is_due(r):
        raise AppError(409, "REMINDER_DUE", "A reminder can only be changed or deleted before it is shown. "
                       "Resolve it instead (a resolved reminder can be reopened).")


def update(db: Session, ctx, r: Reminder, body) -> Reminder:
    _editable(ctx, r)
    if body.scope != r.scope:
        raise validation("A reminder cannot be switched between personal and organization.", "scope")
    before = snapshot(r)
    _apply(db, ctx, r, body)
    db.flush()
    if snapshot(r) != before:
        audit.record(db, ctx, "REMINDER_UPDATED", "reminder", r.id, before, snapshot(r))
    return r


# ------------------------------------------------------------------ 2.7.0 (#628) attachments when resolving
def _attachments(db: Session, r: Reminder) -> list[Attachment]:
    from .attachments import DISPLAY_ORDER
    return list(db.scalars(select(Attachment).where(Attachment.reminder_id == r.id, Attachment.active.is_(True))
                           .order_by(*DISPLAY_ORDER)))


def attachments_out(db: Session, ctx, r: Reminder) -> list[dict]:
    can = r.resolved_at is not None and _can_resolve(ctx, r)
    return [{"id": a.id, "original_filename": a.original_filename, "mime_type": a.mime_type, "size_bytes": a.size_bytes,
             "uploaded_at": a.uploaded_at.isoformat() + "Z", "can_remove": can,
             "content_url": f"/api/reminders/{r.id}/attachments/{a.id}/content"} for a in _attachments(db, r)]


def add_attachment(db: Session, ctx, settings, r: Reminder, filename: str | None, data: bytes,
                   attach_anyway: bool = False) -> Attachment:
    """BR-REM-ATT-001: a resolved reminder takes attachments (PDF, JPEG, PNG, 5 MB) from whoever may resolve it -
    in the Resolve dialog or later. They are the reminder's only: never in a report, not copied to the next
    occurrence, kept when reopened. The caller commits (and discards a newly written file if that fails)."""
    from . import attachments as att_svc
    if not _can_resolve(ctx, r):
        raise forbidden()
    if r.resolved_at is None:
        raise AppError(409, "REMINDER_NOT_RESOLVED", "Attachments are added when the reminder is resolved.")
    clean, detected = att_svc.check_file(filename, data)
    if not attach_anyway:
        import hashlib
        same = db.scalar(select(Attachment).where(Attachment.reminder_id == r.id, Attachment.active.is_(True),
                                                  Attachment.sha256 == hashlib.sha256(data).hexdigest()))
        if same is not None:
            raise AppError(409, "DUPLICATE_ON_RECORD", f"This file is already attached here as \"{same.original_filename}\". "
                           "Attach it again anyway?")
    att, path = att_svc.new_record(db, ctx, settings, data, original_filename=clean, mime_type=detected,
                                   reminder_id=r.id)
    att._new_path = path   # for the router: removed if the commit fails
    return att


def reminder_attachment(db: Session, r: Reminder, att_id: int) -> Attachment:
    a = db.get(Attachment, att_id)
    if a is None or a.reminder_id != r.id or a.workspace_id != r.workspace_id:
        raise not_found("Attachment")
    return a


def remove_attachment(db: Session, ctx, r: Reminder, a: Attachment) -> Attachment:
    """Marked removed with who and when, kept and audited (BR-001: no hard deletes)."""
    from . import attachments as att_svc
    if not _can_resolve(ctx, r):
        raise forbidden()
    if not a.active:
        raise AppError(409, "INVALID_STATE", "Attachment already removed.")
    before = att_svc.snapshot(a)
    a.active, a.removed_at, a.removed_by_user_id = False, utcnow(), ctx.user.id
    db.flush()
    audit.record(db, ctx, "ATTACHMENT_REMOVED", "attachment", a.id, before, att_svc.snapshot(a))
    return a


def _next_brief(db: Session, r: Reminder) -> dict | None:
    n = _next_of(db, r) if r.repeat_unit else None
    return {"id": n.id, "due_date": n.due_date.isoformat()} if n is not None else None


def update_details(db: Session, ctx, r: Reminder, body) -> Reminder:
    """BR-REM-EDIT-001 (#627): Details, the item link and the web links can be changed at any time by whoever may edit
    the reminder - Upcoming, Due or resolved. The required fields (title, dates, show-days-before, scope, repeat) and
    delete stay locked once it's shown (CR-036). A change after the next occurrence exists isn't copied to it (the
    response's next_occurrence says which one to update by hand)."""
    if not _can_edit(ctx, r):
        raise forbidden()
    if (body.link_type is None) != (body.link_id is None):
        raise validation("Choose both what the reminder links to and the item, or neither.", "link_id")
    if body.link_type and _link(db, ctx, body.link_type, body.link_id) is None:
        raise validation("The linked item was not found.", "link_id")
    before = snapshot(r)
    r.details = (body.details or "").strip() or None
    r.link_type, r.link_id = body.link_type, body.link_id
    r.web_links = clean_web_links(body.web_links) or None
    r.updated_by_user_id = ctx.user.id
    db.flush()
    if snapshot(r) != before:
        state = "RESOLVED" if r.resolved_at else ("DUE" if is_due(r) else "UPCOMING")
        audit.record(db, ctx, "REMINDER_UPDATED", "reminder", r.id, before, {**snapshot(r), "edited_while": state})
    return r


def delete(db: Session, ctx, r: Reminder) -> None:
    _editable(ctx, r)
    audit.record(db, ctx, "REMINDER_DELETED", "reminder", r.id, snapshot(r), None)
    db.delete(r)


# ------------------------------------------------------------------ 2.7.0 (#626) the link follows the due date's year
def _fy_on(db: Session, ws_id: int, day: dt.date) -> FiscalYear | None:
    return db.scalar(select(FiscalYear).where(FiscalYear.workspace_id == ws_id, FiscalYear.start_date <= day,
                                              FiscalYear.end_date >= day).limit(1))


def _budget_in(db: Session, b: Budget, fy: FiscalYear) -> tuple[Budget, bool]:
    """Follow b's continuation chain (#89) towards `fy`: (the budget reached, whether it is in `fy`). Budget 0 maps
    to that year's Budget 0; an Other sub-budget follows its parent and takes that year's Other."""
    from . import budgets as bsvc
    if b.is_budget_zero:
        z = db.scalar(select(Budget).where(Budget.fiscal_year_id == fy.id, Budget.is_budget_zero.is_(True)).limit(1))
        return (z, True) if z is not None else (b, False)
    parent = db.get(Budget, b.parent_budget_id) if b.is_other and b.parent_budget_id else None
    cur, seen = (parent or b), set()
    while cur.fiscal_year_id != fy.id and cur.id not in seen:
        seen.add(cur.id)
        nxt = bsvc._continued_by(db, cur.id)
        if nxt is None or db.get(FiscalYear, nxt.fiscal_year_id).start_date > fy.start_date:
            break
        cur = nxt
    if parent is not None:
        if cur is parent:
            return b, False
        if cur.parent_budget_id is not None:       # 2.7.0 (#702): the budget was moved and is a sub-budget itself now
            return cur, cur.fiscal_year_id == fy.id
        _, other = bsvc.children_of(db, cur)
        return (other, cur.fiscal_year_id == fy.id) if other is not None else (b, False)
    return cur, cur.fiscal_year_id == fy.id


def follow_link(db: Session, r: Reminder) -> tuple[str | None, int | None, dict | None]:
    """BR-REM-REPEAT-LINK-001/002: an open occurrence of a repeating reminder (made by resolving the one before)
    linked to a budget or a Fiscal Year links to the version in the Fiscal Year containing its due date: the
    budget that continues the linked one (Historic Budget Traceability, #89), followed step by step.
    Returns (link_type, link_id, notice); the link is unchanged when nothing is to move, and the notice says why
    (warning: that year exists but no budget in it continues the linked one; info: that year isn't created yet)."""
    keep = (r.link_type, r.link_id, None)
    if r.repeat_source_id is None or r.resolved_at is not None or r.link_type not in ("BUDGET", "FISCAL_YEAR") \
            or r.link_id is None:
        return keep
    fy = _fy_on(db, r.workspace_id, r.due_date)
    if r.link_type == "FISCAL_YEAR":
        cur = db.get(FiscalYear, r.link_id)
        if cur is None or cur.end_date >= r.due_date:
            return keep
        if fy is None:
            return (*keep[:2], {"level": "info", "text": f"No Fiscal Year covers {r.due_date.isoformat()} yet; "
                                "the link moves to it when it's created."})
        return "FISCAL_YEAR", fy.id, None
    b = db.get(Budget, r.link_id)
    if b is None or b.status == "DELETED":
        return keep
    bfy = db.get(FiscalYear, b.fiscal_year_id)
    if bfy.end_date >= r.due_date:
        return keep
    if fy is None:
        return (*keep[:2], {"level": "info", "text": f"No Fiscal Year covers {r.due_date.isoformat()} yet; the link "
                            "moves to that year's budget when it's created."})
    found, there = _budget_in(db, b, fy)
    if there:
        return "BUDGET", found.id, None
    ffy = db.get(FiscalYear, found.fiscal_year_id)
    parent = db.get(Budget, found.parent_budget_id) if found.parent_budget_id else None
    return "BUDGET", found.id, {"level": "warning", "text": (
        f"No {fy.display_name} budget continues {budget_label(found, parent)} ({ffy.display_name}). Link one in "
        "Budgets (Historic Budget Traceability) or change this reminder's link.")}


def relink_open(db: Session, ctx) -> int:
    """Move the stored link of every open repeating occurrence that should follow into a later year (#626), each
    change audited as REMINDER_UPDATED. Called after a Fiscal Year is created or copied and after a budget's
    continuation link is set. Returns how many moved."""
    q = select(Reminder).where(Reminder.workspace_id == ctx.workspace_id, Reminder.resolved_at.is_(None),
                               Reminder.repeat_source_id.is_not(None), Reminder.link_type.in_(("BUDGET", "FISCAL_YEAR")))
    moved = 0
    for r in db.scalars(q).all():
        lt, lid, _ = follow_link(db, r)
        if (lt, lid) != (r.link_type, r.link_id):
            before = snapshot(r)
            r.link_type, r.link_id = lt, lid
            db.flush()
            audit.record(db, ctx, "REMINDER_UPDATED", "reminder", r.id, before, {**snapshot(r), "link_followed": True})
            moved += 1
    return moved


def _next_of(db: Session, r: Reminder) -> Reminder | None:
    return db.scalars(select(Reminder).where(Reminder.repeat_source_id == r.id).order_by(Reminder.id)).first()


def _create_next(db: Session, ctx, r: Reminder) -> Reminder | None:
    due = next_due(r)
    if due is None or _next_of(db, r) is not None:
        return None
    n = Reminder(workspace_id=r.workspace_id, scope=r.scope, owner_user_id=r.owner_user_id, title=r.title,
                 details=r.details, due_date=due, notify_days_before=r.notify_days_before, link_type=r.link_type,
                 link_id=r.link_id, repeat_every=r.repeat_every, repeat_unit=r.repeat_unit,
                 repeat_until=r.repeat_until, repeat_anchor=r.repeat_anchor or r.due_date,
                 repeat_nth=r.repeat_nth, repeat_weekdays=r.repeat_weekdays, repeat_count=r.repeat_count,   # #642
                 repeat_weekdays_only=bool(r.repeat_weekdays_only),
                 repeat_index=(r.repeat_index or 0) + 1, repeat_source_id=r.id, updated_by_user_id=ctx.user.id,
                 web_links=list(r.web_links) if r.web_links else None,   # 2.7.0 (#625): copied unchanged
                 assigned_role=r.assigned_role,                          # 2.7.0 (#643)
                 tasks=tasks_svc.copy_unticked(r))       # 2.4.0 (#551): the same checklist, nothing ticked
    db.add(n)
    db.flush()
    lt, lid, _ = follow_link(db, n)                 # 2.7.0 (#626): the link follows into the due date's year
    n.link_type, n.link_id = lt, lid
    db.flush()
    audit.record(db, ctx, "REMINDER_CREATED", "reminder", n.id, None, {**snapshot(n), "repeat_of": r.id})
    return n


def resolve(db: Session, ctx, r: Reminder, note: str | None, stop_repeating: bool = False,
            link_type: str | None = None, link_id: int | None = None) -> Reminder:
    if not _can_resolve(ctx, r):
        raise forbidden()
    if r.resolved_at is not None:
        raise AppError(409, "INVALID_STATE", "This reminder is already resolved.")
    if not is_due(r):
        raise AppError(409, "REMINDER_NOT_DUE", "This reminder is not due yet; edit or delete it instead.")
    if tasks_svc.open_steps(r) and not (note or "").strip():   # 2.4.0 (#551): open steps are kept as skipped
        raise validation("Some steps aren't completed: add a note saying why the reminder is complete anyway.", "note")
    _check_resolution_link(db, ctx, link_type, link_id)          # 2.5.0 (#594)
    before = snapshot(r)
    r.resolved_at, r.resolved_by_user_id, r.resolution_note = utcnow(), ctx.user.id, (note or "").strip() or None
    r.resolution_link_type, r.resolution_link_id = (link_type, link_id) if link_type else (None, None)
    tasks_svc.mark(tasks_svc.objective(r), ctx.user.id)    # 2.4.0 (#551): resolving = ticking the objective
    db.flush()
    audit.record(db, ctx, "REMINDER_RESOLVED", "reminder", r.id, before, snapshot(r))
    if not stop_repeating:
        _create_next(db, ctx, r)
    return r


def reopen(db: Session, ctx, r: Reminder) -> Reminder:
    if not _can_resolve(ctx, r):
        raise forbidden()
    if r.resolved_at is None:
        raise AppError(409, "INVALID_STATE", "This reminder is not resolved.")
    nxt = _next_of(db, r)
    if nxt is not None:
        if nxt.resolved_at is not None:
            raise AppError(409, "REMINDER_NEXT_RESOLVED", "This reminder repeats and its next occurrence has already "
                           "been resolved, so it can no longer be reopened.")
        audit.record(db, ctx, "REMINDER_DELETED", "reminder", nxt.id, {**snapshot(nxt), "repeat_of": r.id}, None)
        db.delete(nxt)
    before = snapshot(r)
    r.resolved_at = r.resolved_by_user_id = r.resolution_note = None
    tasks_svc.mark(tasks_svc.objective(r), None)
    db.flush()
    audit.record(db, ctx, "REMINDER_REOPENED", "reminder", r.id, before, snapshot(r))
    return r


# ------------------------------------------------------------------ 2.4.0 (#551) tasks
class _Kept:
    """An existing step as an incoming item (keeps it unchanged)."""
    def __init__(self, t):
        self.id, self.title, self.contact_kind = t.id, t.title, t.contact_kind
        self.contact_entity_id, self.contact_position, self.function_id = (t.contact_entity_id, t.contact_position,
                                                                           t.function_id)


def _steps_in(r: Reminder) -> list:
    return [_Kept(t) for t in tasks_svc.steps(r)]


def update_tasks(db: Session, ctx, r: Reminder, items, objective=None) -> Reminder:
    """BR-REM-TASK-005: the steps (and every task's contact and app function) stay editable while the reminder is
    shown, by whoever may edit the reminder; the reminder's own fields stay locked. Not once it is resolved."""
    if not _can_edit(ctx, r):
        raise forbidden()
    if r.resolved_at is not None:
        raise AppError(409, "INVALID_STATE", "This reminder is resolved; reopen it to change its tasks.")
    before = snapshot(r)
    tasks_svc.set_tasks(db, r, ctx, items, objective)
    r.updated_by_user_id = ctx.user.id
    db.flush()
    if snapshot(r) != before:
        audit.record(db, ctx, "REMINDER_UPDATED", "reminder", r.id, before, snapshot(r))
    return r


def tick(db: Session, ctx, r: Reminder, tid: int, note: str | None = None) -> Reminder:
    """BR-REM-TASK-001/002: tick a step; ticking the objective resolves the reminder (a note when steps are open)."""
    t = tasks_svc.get_task(r, tid)
    if t.is_objective:
        return resolve(db, ctx, r, note)
    if not _can_resolve(ctx, r):
        raise forbidden()
    if r.resolved_at is not None:
        raise AppError(409, "INVALID_STATE", "This reminder is already resolved.")
    if not is_due(r):
        raise AppError(409, "REMINDER_NOT_DUE", "This reminder isn't shown yet, so its tasks can't be marked completed.")
    if t.done_at is not None:
        raise AppError(409, "INVALID_STATE", "This task is already marked completed.")
    tasks_svc.mark(t, ctx.user.id)
    db.flush()
    audit.record(db, ctx, "REMINDER_TASK_TICKED", "reminder", r.id, None,
                 {"reminder_id": r.id, "task": tasks_svc.task_snapshot(t)})
    return r


def untick(db: Session, ctx, r: Reminder, tid: int) -> Reminder:
    """BR-REM-TASK-002: unticking the objective reopens the reminder; unticking a step of a resolved reminder reopens
    it too (refused as Reopen is)."""
    t = tasks_svc.get_task(r, tid)
    if t.is_objective:
        return reopen(db, ctx, r)
    if not _can_resolve(ctx, r):
        raise forbidden()
    if t.done_at is None:
        raise AppError(409, "INVALID_STATE", "This task isn't marked completed.")
    if r.resolved_at is not None:
        reopen(db, ctx, r)
    before = tasks_svc.task_snapshot(t)
    tasks_svc.mark(t, None)
    db.flush()
    audit.record(db, ctx, "REMINDER_TASK_UNTICKED", "reminder", r.id, {"reminder_id": r.id, "task": before},
                 {"reminder_id": r.id, "task": tasks_svc.task_snapshot(t)})
    return r


# ------------------------------------------------------------------ 2.5.0 (#594): what resolved a reminder
def _target(db: Session, ctx, link_type: str, link_id: int):
    """The linked transaction or event, if it belongs to this workspace."""
    from ..models import Fundraiser, RegisterTransaction
    if link_type == "TRANSACTION":
        t = db.get(RegisterTransaction, link_id)
        a = db.get(BankAccount, t.bank_account_id) if t else None
        return t if a is not None and a.workspace_id == ctx.workspace_id else None
    if link_type == "EVENT":
        f = db.get(Fundraiser, link_id)
        return f if f is not None and f.workspace_id == ctx.workspace_id else None
    return None


def resolution_link(db: Session, ctx, link_type: str | None, link_id: int | None) -> dict | None:
    """Label and address of what resolved the reminder. The address is left out (label only) for a user who can't
    open it: no Register access, or the Events module off / no access."""
    if not link_type or link_id is None:
        return None
    obj = _target(db, ctx, link_type, link_id)
    if obj is None:
        return {"type": link_type, "id": link_id, "label": "The linked item no longer exists", "url": None}
    if link_type == "TRANSACTION":
        from ..money import fmt
        ent = obj.parent_entity
        label = (f"Transaction #{obj.id} — {obj.transaction_date.isoformat()}" + (f", {ent.display_name}" if ent else "")
                 + f", ${fmt(obj.total_cents)}" + (" (VOID)" if obj.status == "VOID" else ""))
        url = f"/register?account={obj.bank_account_id}&txn={obj.id}" if ctx.has("register.view") else None
        return {"type": link_type, "id": obj.id, "label": label, "url": url}
    from . import fundraisers as fsvc
    kind = "Event" if (obj.event_type or "FUNDRAISER") == "EVENT" else "Fundraiser"
    url = f"/fundraisers/{obj.id}" if (fsvc.module_enabled(db, ctx.workspace_id) and ctx.has("fundraiser.view")) else None
    return {"type": link_type, "id": obj.id, "label": f"{kind}: {obj.name}", "url": url}


def _check_resolution_link(db: Session, ctx, link_type: str | None, link_id: int | None) -> None:
    if (link_type is None) != (link_id is None):
        raise validation("Choose both what resolved the reminder and the item, or neither.", "resolution_link_id")
    if link_type and _target(db, ctx, link_type, link_id) is None:
        raise validation("The transaction or event was not found.", "resolution_link_id")


def set_resolution_link(db: Session, ctx, r: Reminder, link_type: str | None, link_id: int | None) -> Reminder:
    """Add, change or remove what resolved a resolved reminder (whoever can resolve it); audited."""
    if not _can_resolve(ctx, r):
        raise forbidden()
    if r.resolved_at is None:
        raise AppError(409, "INVALID_STATE", "Resolve the reminder first; the link is chosen when resolving.")
    _check_resolution_link(db, ctx, link_type, link_id)
    if (r.resolution_link_type, r.resolution_link_id) == (link_type, link_id):
        return r
    before = snapshot(r)
    r.resolution_link_type, r.resolution_link_id = link_type, link_id
    db.flush()
    audit.record(db, ctx, "REMINDER_RESOLUTION_LINK_CHANGED", "reminder", r.id, before, snapshot(r))
    return r


def resolution_link_options(db: Session, ctx, kind: str, q: str | None) -> list[dict]:
    """For the picker: matching transactions (Register access; newest first, at most 30) or events (module on)."""
    from ..models import Fundraiser, RegisterTransaction
    term = (q or "").strip().casefold()
    out = []
    if kind == "TRANSACTION":
        if not ctx.has("register.view"):
            return []
        rows = db.scalars(select(RegisterTransaction).join(BankAccount, BankAccount.id == RegisterTransaction.bank_account_id)
                          .where(BankAccount.workspace_id == ctx.workspace_id, RegisterTransaction.status != "DELETED")
                          .order_by(RegisterTransaction.transaction_date.desc(), RegisterTransaction.id.desc()).limit(2000))
        for t in rows:
            item = resolution_link(db, ctx, "TRANSACTION", t.id)
            text = f"{item['label']} {' '.join(a.description or '' for a in t.live_allocations)} {t.check_number or ''}"
            if term and term not in text.casefold():
                continue
            out.append(item)
            if len(out) >= 30:
                break
        return out
    from . import fundraisers as fsvc
    if not fsvc.module_enabled(db, ctx.workspace_id) or not ctx.has("fundraiser.view"):
        return []
    for f in db.scalars(select(Fundraiser).where(Fundraiser.workspace_id == ctx.workspace_id)
                        .order_by(Fundraiser.start_date.desc(), Fundraiser.id.desc())):
        item = resolution_link(db, ctx, "EVENT", f.id)
        if term and term not in item["label"].casefold():
            continue
        out.append({**item, "label": f"{item['label']} ({f.start_date.isoformat()})"})
        if len(out) >= 30:
            break
    return out
