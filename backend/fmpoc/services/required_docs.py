"""2.7.0 (#673): Required documentation - the organization's choice of which documentation and closing checks block
approval and closing (BR-REQDOC-001..006).

Each setting is on by default and then works exactly as before. An Administrator can turn one off (System/About
-> General, or the setup screens); its blocker then becomes a warning, which is recorded with the year (BR-REQDOC-003).
Turning off "Uncleared Transactions" needs the typed confirmation text, which the server checks (BR-REQDOC-006).
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from .. import audit
from ..errors import AppError
from ..models import Workspace

FLAGS = ("require_approval_document", "require_audit_signoff", "require_cleared_to_close")
CONFIRM_TEXT = "ALLOW UNCLEARED"

# What each relaxed check is called on the Fiscal Year page, the Close report and in the audit log
RELAXED_TEXT = {
    "APPROVAL_DOCUMENT": "an approval document",
    "AUDIT_SIGNOFF": "an Audit Signoff",
    "UNCLEARED_TRANSACTIONS": "all transactions cleared",
}


def settings(ws: Workspace | None) -> dict:
    """The three settings; an unknown workspace gets the defaults (all required)."""
    # a new workspace's columns are None until it is flushed: that is the default, on
    return {k: (True if ws is None or getattr(ws, k) is None else bool(getattr(ws, k))) for k in FLAGS}


def get(db: Session, ws_id: int | None) -> dict:
    return settings(db.get(Workspace, ws_id) if ws_id else None)


def confirmed(text: str | None) -> bool:
    return (text or "").strip().upper() == CONFIRM_TEXT


def check_confirmation(turning_off_cleared: bool, confirm_text: str | None) -> None:
    """BR-REQDOC-006: turning off Uncleared Transactions needs the exact confirmation text (any case)."""
    if turning_off_cleared and not confirmed(confirm_text):
        raise AppError(422, "CONFIRMATION_TEXT_REQUIRED",
                       f"Type {CONFIRM_TEXT} to allow a Fiscal Year to be closed with uncleared transactions.",
                       errors=[{"field": "confirm_text", "message": f"Type {CONFIRM_TEXT} to confirm."}])


def apply(ws: Workspace, values: dict, confirm_text: str | None) -> tuple[dict, dict]:
    """Sets the given values (None = unchanged) on the workspace. Returns (before, after) of what changed."""
    before = settings(ws)
    new = {k: (before[k] if values.get(k) is None else bool(values[k])) for k in FLAGS}
    check_confirmation(before["require_cleared_to_close"] and not new["require_cleared_to_close"], confirm_text)
    changed = [k for k in FLAGS if new[k] != before[k]]
    for k in changed:
        setattr(ws, k, new[k])
    return {k: before[k] for k in changed}, {k: new[k] for k in changed}


def update(db: Session, ctx, values: dict, confirm_text: str | None) -> dict:
    """System/About -> General -> Required documentation. Every change is audited (BR-REQDOC-001)."""
    ws = db.get(Workspace, ctx.workspace_id)
    before, after = apply(ws, values, confirm_text)
    if after:
        extra = {"uncleared_confirmed": True} if after.get("require_cleared_to_close") is False else {}
        audit.record(db, ctx, "REQUIRED_DOCUMENTATION_CHANGED", "workspace", ws.id, before, {**after, **extra},
                     category="SECURITY")
    return settings(ws)


def relaxed_lines(record: dict | None, event: str) -> list[str]:
    """Plain sentences for a year approved or closed under a relaxed requirement (BR-REQDOC-003), e.g.
    "Closed without an Audit Signoff: not required by this organization's settings." """
    if not record:
        return []
    word = "Approved" if event == "approved" else "Closed"
    out = []
    for code in record.get("relaxed") or []:
        what = RELAXED_TEXT.get(code, code)
        if code == "UNCLEARED_TRANSACTIONS":
            n = len(record.get("uncleared_transaction_ids") or [])
            out.append(f"{word} with {n} uncleared transaction(s): clearing was not required by this organization's settings.")
        else:
            out.append(f"{word} without {what}: not required by this organization's settings.")
    return out
