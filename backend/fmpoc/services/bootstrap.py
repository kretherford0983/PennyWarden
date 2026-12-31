"""First-run initialization (BR-INIT-001..004, AC-SEC-001, AC-INIT-*)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import audit
from ..errors import AppError
from ..models import Entity, Role, User, UserRole, Workspace, utcnow
from ..permissions import ADMINISTRATOR, COMBINED, LOCAL_FIRST_USER_ROLES, ROLE_DEFS
from ..security import crypto
from ..security.passwords import hash_password

MULTIPLE_ENTITY_NUMBER = "ENT-000000"


def current_workspace(db: Session) -> Workspace | None:
    return db.scalar(select(Workspace).where(Workspace.bootstrap_completed_at.is_not(None)).order_by(Workspace.id))


def is_initialized(db: Session) -> bool:
    """Bootstrap state - not mere existence of a database file (docs/06 v1.1, AC-INIT-008)."""
    ws = current_workspace(db)
    if ws is None:
        return False
    admin = db.scalar(
        select(User.id)
        .join(UserRole, UserRole.user_id == User.id)
        .join(Role, Role.id == UserRole.role_id)
        .where(User.workspace_id == ws.id, Role.code == ADMINISTRATOR)
        .limit(1)
    )
    return admin is not None


def seed_roles(db: Session) -> dict[str, Role]:
    existing = {r.code: r for r in db.scalars(select(Role))}
    for code, name, domain in ROLE_DEFS:
        if code not in existing:
            r = Role(code=code, name=name, security_domain=domain)
            db.add(r)
            existing[code] = r
    db.flush()
    return existing


def initialize(db: Session, settings, ctx, *, workspace_name: str, username: str, email: str, password: str,
               first_name: str | None = None, last_name: str | None = None,
               required: dict | None = None, confirm_text: str | None = None, theme: str = "light") -> User:
    if is_initialized(db):
        raise AppError(409, "ALREADY_INITIALIZED", "The application has already been initialized.")
    km = crypto.load_or_create_key(settings.secrets_dir)
    ws = db.scalar(select(Workspace).where(Workspace.bootstrap_completed_at.is_(None)).order_by(Workspace.id))
    if ws is None:
        ws = Workspace(name=workspace_name)
        db.add(ws)
    ws.name = workspace_name
    from . import required_docs            # 2.7.0 (#673, AC-REQDOC-006): the setup screens' Required documentation
    required_docs.apply(ws, required or {}, confirm_text)
    ws.key_check = km.check_value
    ws.next_entity_number = 1
    db.flush()
    roles = seed_roles(db)
    # 1.9.0 (#54): on a local install the first user holds every role (one person runs the organization's books);
    # a server keeps the Administrator alone in the Administrator domain
    first_roles = LOCAL_FIRST_USER_ROLES if settings.mode == "local" else [ADMINISTRATOR]
    admin = User(
        workspace_id=ws.id,
        username=username,
        username_normalized=username.lower(),
        email=email,
        display_name=username,   # 1.7.1 (#47): required; the Administrator changes it under Users
        first_name=first_name, last_name=last_name,   # 2.0.0 (#134)
        password_hash=hash_password(password),
        active=True,
        security_domain=COMBINED if len(first_roles) > 1 else "ADMINISTRATOR",
        theme=theme if theme in ("light", "dark") else "light",   # 2.7.0: the setup screens' Light/Dark choice
        password_changed_at=utcnow(),
    )
    db.add(admin)
    db.flush()
    for code in first_roles:
        db.add(UserRole(user_id=admin.id, role_id=roles[code].id))
    if not db.scalar(select(Entity).where(Entity.workspace_id == ws.id, Entity.is_system.is_(True))):
        db.add(Entity(
            workspace_id=ws.id, entity_number=MULTIPLE_ENTITY_NUMBER, entity_type="SYSTEM",
            organization_name="Multiple", is_system=True, active=True, name_key="multiple",
        ))
    from . import organization            # 2.1.0 (#314): the organization itself, as an entity
    organization.ensure(db, ws)
    ws.bootstrap_completed_at = utcnow()
    db.flush()
    db.refresh(admin)
    ctx.workspace_id, ctx.user = ws.id, admin
    audit.record(db, ctx, "SYSTEM_INITIALIZED", "workspace", ws.id, None,
                 {"workspace_name": ws.name, "admin_username": admin.username, "admin_email": admin.email,
                  "admin_roles": first_roles, "mode": settings.mode,
                  "required_documentation": required_docs.settings(ws)},
                 category="SECURITY")
    return admin


def apply_setup(db: Session, ctx, body) -> None:
    """2.7.0 (#683): the staged setup's choices, saved in the same transaction as initialize (all or nothing). Each is
    applied as if the Administrator had made it afterwards in System/About, and audited the same way."""
    import base64
    import binascii
    from . import org_logos, organization
    from . import admin_settings as adm
    if body.organization is not None:
        from .organization import ProfileIn
        given = body.organization.model_dump(exclude_unset=True)
        if any(v for v in given.values()):
            organization.update(db, ctx, ProfileIn(name=body.workspace_name, **given))
    if body.modules is not None:
        from . import donations, fundraisers, invoices
        from .checkprint import service as checks
        for key, svc in (("fundraisers", fundraisers), ("checks", checks), ("donations", donations),
                         ("invoices", invoices)):
            if getattr(body.modules, key):
                svc.set_module(db, ctx, True)
    if body.backup_warning_days is not None:
        adm.set_backup_warning_days(db, ctx, body.backup_warning_days)
    if body.logo_png_base64:
        try:
            data = base64.b64decode(body.logo_png_base64, validate=True)
        except (binascii.Error, ValueError):
            raise AppError(422, "VALIDATION_ERROR", "The logo could not be read.",
                           errors=[{"field": "logo", "message": "Choose a PNG or JPEG file."}])
        if len(data) > org_logos.MAX_BYTES:
            raise AppError(413, "FILE_TOO_LARGE", "A logo may not exceed 2 MB.")
        org_logos.set_logo(db, ctx, "full", data)
    db.flush()
