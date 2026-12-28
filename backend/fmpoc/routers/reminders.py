"""v1.6.3 CR-036: reminders and notifications API."""
from __future__ import annotations

from typing import Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..deps import Ctx, get_db, require
from ..errors import AppError, forbidden
from ..schemas import ReminderDetailsIn, ReminderIn, ReminderResolutionLinkIn, ReminderResolveIn, ReminderTasksIn, ReminderTickIn
from ..services import reminders as svc

router = APIRouter(prefix="/api/reminders", tags=["reminders"])
viewer = require("reminder.view")


@router.get("")
def list_reminders(view: Literal["due", "soon", "upcoming", "resolved"] = "due",
                   range: Literal["3m", "6m", "9m", "fy_this", "fy_last", "fy_2", "all"] = "3m",   # 2.7.0 (#644)
                   who: Literal["mine", "others", "all"] = "mine",                                 # 2.7.0 (#643)
                   db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    return svc.listing(db, ctx, view, range, who)


@router.get("/resolved-ranges")
def resolved_ranges(db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    """2.7.0 (#644): the Resolved tab's date choices, with the Fiscal Years' names and dates."""
    return svc.resolved_ranges(db, ctx)


@router.get("/resolution-link-options")
def resolution_link_options(kind: Literal["TRANSACTION", "EVENT"], q: str | None = None, db: Session = Depends(get_db),
                            ctx: Ctx = Depends(viewer)):
    """2.5.0 (#594): candidates for "what resolved it" (transactions need Register access, events the module)."""
    return svc.resolution_link_options(db, ctx, kind, (q or "")[:100])


@router.get("/count")
def count(db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    return {"due": svc.due_count(db, ctx)}


@router.post("", status_code=201)
def create(body: ReminderIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.create(db, ctx, body)
    db.commit()
    return svc.out(db, ctx, r)


@router.put("/{rid}")
def update(rid: int, body: ReminderIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.update(db, ctx, svc.get(db, ctx, rid), body)
    db.commit()
    return svc.out(db, ctx, r)


@router.put("/{rid}/details")
def update_details(rid: int, body: ReminderDetailsIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    """2.7.0 (#627): Details, the item link and the web links - also while Due and after resolving."""
    r = svc.update_details(db, ctx, svc.get(db, ctx, rid), body)
    db.commit()
    return svc.out(db, ctx, r)


# 2.7.0 (#628): attachments of a resolved reminder - served only here, with the reminder's own visibility
@router.post("/{rid}/attachments", status_code=201)
async def add_attachment(rid: int, request: Request, file: UploadFile = File(...), attach_anyway: bool = False,
                         db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    from ..services import attachments as att_svc
    r = svc.get(db, ctx, rid)
    if not svc._can_resolve(ctx, r):        # authorize before reading the body into memory
        raise forbidden()
    data = await att_svc.read_limited(file)
    path = None
    try:
        a = svc.add_attachment(db, ctx, request.app.state.settings, r, file.filename, data, attach_anyway)
        path = getattr(a, "_new_path", None)
        db.commit()
    except Exception:
        db.rollback()
        att_svc.discard_new_file(path)
        raise
    return svc.out(db, ctx, r)


@router.get("/{rid}/attachments/{aid}/content")
def attachment_content(rid: int, aid: int, request: Request, download: bool = False, db: Session = Depends(get_db),
                       ctx: Ctx = Depends(viewer)):
    from ..services import attachments as att_svc
    a = svc.reminder_attachment(db, svc.get(db, ctx, rid), aid)
    path = att_svc.path_for(request.app.state.settings, a)
    if not path.is_file():
        raise AppError(404, "NOT_FOUND", "Attachment content not found.")
    ascii_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in a.original_filename)[:100]
    headers = {
        "Content-Disposition": f"{'attachment' if download else 'inline'}; filename=\"{ascii_name}\"; "
                               f"filename*=UTF-8''{quote(a.original_filename)}",
        "X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store", "X-Frame-Options": "SAMEORIGIN",
        "Content-Security-Policy": "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; object-src 'self'; "
                                   "plugin-types application/pdf; frame-ancestors 'self'",
    }
    return FileResponse(path, media_type=a.mime_type, headers=headers)


@router.post("/{rid}/attachments/{aid}/remove")
def remove_attachment(rid: int, aid: int, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.get(db, ctx, rid)
    svc.remove_attachment(db, ctx, r, svc.reminder_attachment(db, r, aid))
    db.commit()
    return svc.out(db, ctx, r)


@router.delete("/{rid}")
def delete(rid: int, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    svc.delete(db, ctx, svc.get(db, ctx, rid))
    db.commit()
    return {"deleted": True}


@router.post("/{rid}/resolve")
def resolve(rid: int, body: ReminderResolveIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.resolve(db, ctx, svc.get(db, ctx, rid), body.note, body.stop_repeating,
                    body.resolution_link_type, body.resolution_link_id)
    db.commit()
    return svc.out(db, ctx, r)


@router.put("/{rid}/resolution-link")
def resolution_link(rid: int, body: ReminderResolutionLinkIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    """2.5.0 (#594): add, change or remove what resolved a resolved reminder."""
    r = svc.set_resolution_link(db, ctx, svc.get(db, ctx, rid), body.resolution_link_type, body.resolution_link_id)
    db.commit()
    return svc.out(db, ctx, r)


@router.post("/{rid}/reopen")
def reopen(rid: int, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.reopen(db, ctx, svc.get(db, ctx, rid))
    db.commit()
    return svc.out(db, ctx, r)


# 2.4.0 (#551): the checklist
@router.put("/{rid}/tasks")
def update_tasks(rid: int, body: ReminderTasksIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.update_tasks(db, ctx, svc.get(db, ctx, rid), body.tasks, body.objective)
    db.commit()
    return svc.out(db, ctx, r)


@router.post("/{rid}/tasks/{tid}/tick")
def tick(rid: int, tid: int, body: ReminderTickIn, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.tick(db, ctx, svc.get(db, ctx, rid), tid, body.note)
    db.commit()
    return svc.out(db, ctx, r)


@router.post("/{rid}/tasks/{tid}/untick")
def untick(rid: int, tid: int, db: Session = Depends(get_db), ctx: Ctx = Depends(viewer)):
    r = svc.untick(db, ctx, svc.get(db, ctx, rid), tid)
    db.commit()
    return svc.out(db, ctx, r)
