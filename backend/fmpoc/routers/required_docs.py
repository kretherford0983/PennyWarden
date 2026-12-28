"""2.7.0 (#673): System/About -> General -> Required documentation (BR-REQDOC-001..006)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..deps import Ctx, get_db, require
from ..schemas import RequiredDocsIn
from ..services import required_docs as svc

router = APIRouter(prefix="/api", tags=["required documentation"])


@router.get("/system/required-documentation")
def get_settings(db: Session = Depends(get_db), ctx: Ctx = Depends(require("system.about"))):
    """Every role can read it: the Fiscal Year page shows what is required (BR-REQDOC-005)."""
    return {**svc.get(db, ctx.workspace_id), "confirm_text": svc.CONFIRM_TEXT}


@router.put("/system/required-documentation")
def set_settings(body: RequiredDocsIn, db: Session = Depends(get_db), ctx: Ctx = Depends(require("system.manage"))):
    out = svc.update(db, ctx, body.model_dump(exclude={"confirm_text"}), body.confirm_text)
    db.commit()
    return {**out, "confirm_text": svc.CONFIRM_TEXT}
