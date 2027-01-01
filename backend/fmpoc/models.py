"""SQLAlchemy ORM models (docs/07). Monetary values are stored as integer cents to avoid
floating point storage in SQLite; the API exposes decimal strings with 2 places."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    MetaData,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import false as sa_false
from sqlalchemy import true as sa_true
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING)


# ---------------------------------------------------------------- workspace / security
class Workspace(Base):
    __tablename__ = "workspace"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    # Bootstrap marker (BR-INIT-003 / docs/06 v1.1): set only in the same DB transaction that
    # creates the admin, roles and seed records. Empty/partial DBs therefore remain uninitialized.
    bootstrap_completed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    # Key check value of the portable encryption key; detects key/database mismatch.
    key_check: Mapped[str | None] = mapped_column(String(64), nullable=True)
    next_entity_number: Mapped[int] = mapped_column(Integer, default=1)
    # v1.6.0 CR-033: optional modules, switched on by an Administrator
    fundraisers_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.0.0 (#156): the Payments module
    checks_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.1.0 (#312): the Donations module (optional; donation receipt letters)
    donations_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.4.0 (#251): the Invoices module (optional)
    invoices_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.7.0 (#673, BR-REQDOC-001): Required documentation - each on by default; off turns its blocker into a warning
    require_approval_document: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    require_audit_signoff: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    require_cleared_to_close: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    # 2.0.0 (#126): Administrators are warned after this many days without a backup (0 = off)
    backup_warning_days: Mapped[int] = mapped_column(Integer, default=7, server_default="7", nullable=False)
    # 2.0.0 (#130): maintenance mode - on while a message is set (from maintenance_starts_at, if given): everyone but
    # Administrators can read but not change anything
    maintenance_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    maintenance_starts_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)   # UTC
    maintenance_set_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    maintenance_set_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    # 2.0.0 (#125): the last reinitialize, for the banner every user sees until an Administrator acknowledges it
    reinitialized_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    reinitialized_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reinitialize_backup: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reinitialize_ack_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    reinitialize_ack_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # 2.2.0 (#243): the published demo. Set only by scripts/build_demo.py (directly in the database file) - no web or API
    # path writes it. While set: local loopback only, reset to demo-pristine/ on every start, the demo banner.
    demo_mode: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)


class Role(Base):
    __tablename__ = "role"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    security_domain: Mapped[str] = mapped_column(String(20))


class User(Base):
    __tablename__ = "app_user"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    username: Mapped[str] = mapped_column(String(64))
    username_normalized: Mapped[str] = mapped_column(String(64))
    email: Mapped[str] = mapped_column(String(254))
    display_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    # 2.0.0 (#134): real names - required for every account (users from before 2.0.0 get them from an Administrator)
    first_name: Mapped[str | None] = mapped_column(String(60), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(60), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    security_domain: Mapped[str] = mapped_column(String(20))  # ADMINISTRATOR | FINANCIAL | AUDITOR
    theme: Mapped[str] = mapped_column(String(10), default="light")
    nav_collapsed: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)  # v1.3 CR-014
    dashboard_charts: Mapped[str | None] = mapped_column(String(200), nullable=True)  # v1.4.1 CR-020 (comma list)
    dashboard_layout: Mapped[str | None] = mapped_column(String(200), nullable=True)  # v1.5.0 CR-031 (comma list)
    # 2.0.0 (#164): the bank account of this user's last payment (Payments module), preselected next time
    last_payment_account_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.1.0 (#262): the user's register sort, "<column>:<asc|desc>" (None = Date, oldest first)
    register_sort: Mapped[str | None] = mapped_column(String(40), nullable=True)
    # 2.2.0 (#316): how this user sees and sorts Individuals - FIRST_LAST (None) or LAST_FIRST
    name_order: Mapped[str | None] = mapped_column(String(12), nullable=True)
    # 2.2.0 (#351): Fundraiser series years - None (newest first) or "asc"
    fundraiser_series_sort: Mapped[str | None] = mapped_column(String(4), nullable=True)
    # 2.7.0 (#641): near-term reminders shown this many months before their show date (0 = off, tab hidden)
    reminder_soon_months: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    # 2.3.0 (#375): the Reports screen's recently run (last 5) and each report's last options - JSON, parameters only
    report_prefs: Mapped[str | None] = mapped_column(Text, nullable=True)
    password_changed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    # 1.8.0 (#113): failed attempts in a row (sign-in passwords and Forgot password answers / codes together),
    # escalating locks, the temporary password from the host `reset-password`, the question currently offered by
    # Forgot password, and the notices shown once at the next sign-in.
    failed_attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    locked_until: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    reset_question_slot: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reset_question_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    notice_failed_attempts_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    notice_password_reset_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    notice_password_reset_method: Mapped[str | None] = mapped_column(String(30), nullable=True)

    roles: Mapped[list[Role]] = relationship(secondary="user_role", lazy="selectin")

    __table_args__ = (UniqueConstraint("workspace_id", "username_normalized", name="uq_user_ws_username"),)

    @property
    def role_codes(self) -> set[str]:
        return {r.code for r in self.roles}


class UserRole(Base):
    __tablename__ = "user_role"
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("role.id"), primary_key=True)


class AuthSession(Base):
    __tablename__ = "auth_session"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)  # sha256 of the cookie value
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    csrf_token: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    last_seen_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    expires_at: Mapped[dt.datetime] = mapped_column(DateTime)
    revoked_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    # v1.4.1 CR-018: NULL = fully signed in; VERIFY / ENROLL = password accepted, MFA step outstanding
    mfa_pending: Mapped[str | None] = mapped_column(String(10), nullable=True)
    # 2.0.0 (#127): the client address of the latest request (shown to Administrators in the sessions list)
    client_ip: Mapped[str | None] = mapped_column(String(64), nullable=True)


# ---------------------------------------------------------------- fiscal years / budgets
class FiscalYear(Base):
    __tablename__ = "fiscal_year"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    identifier: Mapped[str] = mapped_column(String(20))
    display_name: Mapped[str] = mapped_column(String(24))
    start_date: Mapped[dt.date] = mapped_column(Date, index=True)
    end_date: Mapped[dt.date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(10), default="DRAFT", index=True)
    approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    closed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    closed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    exception_confirmed: Mapped[str | None] = mapped_column(String(40), nullable=True)
    # v1.3 CR-007: the organization produces no approval document (strong warning when set)
    approval_no_attachment: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    approval_no_attachment_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    approval_no_attachment_set_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    approval_no_attachment_set_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.7.0 (#673, BR-REQDOC-003): the Required documentation settings when the year was approved / closed, and what
    # was relaxed ({"settings": {...}, "relaxed": [...], "uncleared_transaction_ids": [...]}); null = nothing recorded
    approved_requirements: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    closed_requirements: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # 2.7.1 (#729): Finalize for Reporting - final for the reports, not closed yet (empty again when reopened)
    finalized_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    finalized_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    __table_args__ = (UniqueConstraint("workspace_id", "identifier", name="uq_fy_ws_identifier"),)


class FiscalYearFinalization(Base):
    """2.7.1 (#729): each time a Fiscal Year was finalized for reporting, with the figures of that moment
    (services/finalization.figures), and its reopening. Never deleted (BR-001)."""
    __tablename__ = "fiscal_year_finalization"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscal_year.id"), index=True)
    finalized_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    finalized_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    figures: Mapped[dict] = mapped_column(JSON)
    reopened_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    reopened_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reopen_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)


class Budget(Base):
    __tablename__ = "budget"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscal_year.id"), index=True)
    parent_budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True, index=True)
    parent_code: Mapped[str] = mapped_column(String(10))
    child_code: Mapped[str | None] = mapped_column(String(6), nullable=True)
    name: Mapped[str] = mapped_column(String(120))
    budget_type: Mapped[str] = mapped_column(String(10))  # INCOME | EXPENSE
    amount_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    requested_amount_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="DRAFT")  # DRAFT|APPROVED|REJECTED|INACTIVE|DELETED (1.7.3)
    locked: Mapped[bool] = mapped_column(Boolean, default=False)
    system_managed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_other: Mapped[bool] = mapped_column(Boolean, default=False)
    is_budget_zero: Mapped[bool] = mapped_column(Boolean, default=False)
    # 1.8.0 (#89): the budget of an earlier Fiscal Year this one continues (independent of the code, so a budget can
    # be renumbered and keep its history). At most one later budget continues a budget (checked in the service).
    continues_budget_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.2.0 (#381): or the budget from before PennyWarden this one continues (at most one of the two is set; at most one
    # budget continues a former budget - checked in the service). Any level, same type; Other may continue one.
    continues_former_budget_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # 2.4.0 (#250): Invoiced Income - set on an Income parent, carried by its sub-budgets and Other (BR-016)
    invoiced_income: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    __table_args__ = (Index("ix_budget_fy_type_status", "fiscal_year_id", "budget_type", "status"),)


# ---------------------------------------------------------------- entities / accounts
class Entity(Base):
    __tablename__ = "entity"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    entity_number: Mapped[str] = mapped_column(String(16))
    entity_type: Mapped[str] = mapped_column(String(14))  # INDIVIDUAL | ORGANIZATION | SYSTEM
    organization_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # 2.2.0 (#316): the person of an Individual, the contact person of an Organization (was primary_contact)
    first_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    name_review: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.2.0 (#315): the display name and mailing address when "same as" is unticked (empty = same: read-time fallback)
    display_name_custom: Mapped[str | None] = mapped_column(String(200), nullable=True)
    mailing_address_line1: Mapped[str | None] = mapped_column(String(200), nullable=True)
    mailing_address_line2: Mapped[str | None] = mapped_column(String(200), nullable=True)
    mailing_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    mailing_state_region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    mailing_postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    mailing_country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # 1.6.7: position in the organization (individuals only), offered as the signer's title on the audit review
    # signature page and the cash count sheet
    position: Mapped[str | None] = mapped_column(String(60), nullable=True)
    address_line1: Mapped[str | None] = mapped_column(String(200), nullable=True)
    address_line2: Mapped[str | None] = mapped_column(String(200), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state_region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    email: Mapped[str | None] = mapped_column(String(254), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_financial_institution: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    # 2.1.0 (#314): the organization itself - one per workspace, maintained by Administrators in System/About
    is_organization: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    ein: Mapped[str | None] = mapped_column(String(10), nullable=True)       # 12-3456789 (#314; other entities #315)
    # 2.4.0 polish (#485): invoices to a tax-exempt customer charge no sales tax (drafts and new revisions)
    tax_exempt: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    tax_exempt_certificate: Mapped[str | None] = mapped_column(String(60), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    name_key: Mapped[str] = mapped_column(String(200), index=True)  # normalized name for duplicate search
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    __table_args__ = (UniqueConstraint("workspace_id", "entity_number", name="uq_entity_ws_number"),)

    @property
    def primary_contact(self) -> str:
        """The person's full name, "First Last" (2.2.0, #316: stored as first and last name)."""
        return " ".join(x for x in (self.first_name, self.last_name) if x)

    @property
    def legal_name(self) -> str:
        """2.2.0 (#315): the name - for "Pay to the order of", envelopes, the letter's address block and receipts."""
        if self.entity_type == "INDIVIDUAL":
            return self.primary_contact
        return self.organization_name or ""

    @property
    def display_name(self) -> str:
        """2.2.0 (#315): the display name everywhere else (register, pickers, lists, reports); falls back to the name."""
        return (self.display_name_custom or "").strip() or self.legal_name

    MAILING_FIELDS = ("address_line1", "address_line2", "city", "state_region", "postal_code", "country")

    @property
    def mailing_same(self) -> bool:
        return not any(getattr(self, "mailing_" + f) for f in self.MAILING_FIELDS)

    def mailing(self, field: str):
        """2.2.0 (#315): a mailing address field - the address's own when *Mailing address same as Address*."""
        return getattr(self, field) if self.mailing_same else getattr(self, "mailing_" + field)


class BankAccount(Base):
    __tablename__ = "bank_account"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    financial_institution_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"))
    account_name: Mapped[str] = mapped_column(String(120))
    account_type: Mapped[str] = mapped_column(String(30))
    account_subtype: Mapped[str | None] = mapped_column(String(60), nullable=True)
    account_number_ciphertext: Mapped[str] = mapped_column(Text)
    account_number_fingerprint: Mapped[str] = mapped_column(String(64))
    account_number_visible_suffix: Mapped[str] = mapped_column(String(4))
    register_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    # 1.7.1 (#74): order set by Budget Managers; only the order within a group (Checking & Savings / Investments and
    # Other) matters. New accounts go to the end of their group.
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    interest_rate: Mapped[str | None] = mapped_column(String(12), nullable=True)  # decimal percent string
    opening_balance_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    opening_balance_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    # 2.2.0 (#348): when the account was really opened (empty = it existed before PennyWarden)
    account_opened_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    manual_current_balance_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="ACTIVE", index=True)  # ACTIVE | CLOSED
    closed_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    close_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    institution: Mapped[Entity] = relationship(lazy="joined")

    __table_args__ = (
        UniqueConstraint("workspace_id", "account_number_fingerprint", name="uq_bank_ws_fingerprint"),
    )


class BankAccountBalance(Base):
    """1.7.3 (#88): dated balance history of a non-register account. Never deleted (BR-001). 2.3.0 (#391): an entry
    can be corrected (amount and/or "as of" date) or retired, each with a reason; a retired entry no longer counts.
    For the same "as of" date the one entered last counts. The account's current balance
    (manual_current_balance_cents) is the counted entry with the latest "as of" date."""
    __tablename__ = "bank_account_balance"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("bank_account.id"), index=True)
    as_of_date: Mapped[dt.date] = mapped_column(Date)
    balance_cents: Mapped[int] = mapped_column(BigInteger)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source: Mapped[str] = mapped_column(String(12), default="UPDATE")  # OPENING | UPDATE | UPGRADE
    entered_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    entered_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 (#391): Correct (the last correction: when, who, why, and the values it replaced) and Retire
    corrected_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    corrected_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    correct_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    previous_balance_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    previous_as_of_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)

    __table_args__ = (Index("ix_bank_account_balance_account_date", "bank_account_id", "as_of_date"),)


class FiscalYearBalanceChange(Base):
    """2.3.0 (#391): a non-register balance changed inside a Closed Fiscal Year (Budget Admins only, confirmed, with a
    reason). Shown as "Balance changed after close" on the Fiscal Year page and in its reports."""
    __tablename__ = "fiscal_year_balance_change"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscal_year.id"), index=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("bank_account.id"))
    balance_entry_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(10))          # ADD | CORRECT | RETIRE
    before_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    after_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[str] = mapped_column(String(500))
    changed_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    changed_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


# ---------------------------------------------------------------- register
class RegisterTransaction(Base):
    __tablename__ = "register_transaction"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("bank_account.id"), index=True)
    transaction_type: Mapped[str] = mapped_column(String(10))  # DEPOSIT | WITHDRAWAL
    transaction_date: Mapped[dt.date] = mapped_column(Date, index=True)
    entry_timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    clear_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True, index=True)
    parent_entity_id: Mapped[int | None] = mapped_column(ForeignKey("entity.id"), nullable=True)
    check_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="ACTIVE", index=True)  # ACTIVE | VOID | DELETED (1.7.3)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    void_reason: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    voided_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    voided_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    # v1.2 (migration 0003) - linked transfer legs share a group id
    transfer_group: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    # v1.2 - user explicitly records that no supporting attachment will be provided (e.g. bank interest)
    no_attachment: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    no_attachment_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    no_attachment_set_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    no_attachment_set_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 1.7.3 (#53): marked Deleted by a Register Admin (uncleared only); kept for Auditors and the audit trail
    deleted_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    deleted_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    delete_reason: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    # 2.1.0 (#260): a withdrawal paid electronically (no physical check). The optional number is either a check number
    # from the organization's own sequence (check_number, CR-011/CR-012) or a bank/vendor reference (never in the
    # check sequence).
    electronic_payment: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    payment_method: Mapped[str | None] = mapped_column(String(20), nullable=True)
    payment_method_other: Mapped[str | None] = mapped_column(String(60), nullable=True)
    payment_reference: Mapped[str | None] = mapped_column(String(40), nullable=True)

    allocations: Mapped[list["TransactionAllocation"]] = relationship(
        back_populates="transaction", lazy="selectin", order_by="TransactionAllocation.id"
    )
    parent_entity: Mapped[Entity | None] = relationship(lazy="joined")

    @property
    def live_allocations(self) -> list["TransactionAllocation"]:
        return [a for a in self.allocations if a.removed_at is None]

    @property
    def total_cents(self) -> int:
        """BR-046: the parent total is always derived from its allocations."""
        return sum(a.amount_cents for a in self.live_allocations)


class TransactionAllocation(Base):
    __tablename__ = "transaction_allocation"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("register_transaction.id"), index=True)
    budget_id: Mapped[int] = mapped_column(ForeignKey("budget.id"), index=True, nullable=False)
    entity_id: Mapped[int | None] = mapped_column(ForeignKey("entity.id"), nullable=True)
    invoice_number: Mapped[str | None] = mapped_column(String(60), nullable=True)
    # 2.0.0 (#165): optional date of the invoice (withdrawals), printed in the payment cover letter
    invoice_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # v1.2.1 (migration 0004) - per-allocation "no attachment will be provided" marker
    no_attachment: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    no_attachment_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    no_attachment_set_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    no_attachment_set_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Allocations removed from a transaction during an edit are retained (never hard deleted).
    removed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)

    transaction: Mapped[RegisterTransaction] = relationship(back_populates="allocations")
    budget: Mapped[Budget] = relationship(lazy="joined")
    entity: Mapped[Entity | None] = relationship(lazy="joined")


class FiscalYearReview(Base):
    __tablename__ = "fiscal_year_review"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    transaction_allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"), index=True)
    category: Mapped[str] = mapped_column(String(20))  # CROSS_FY | NO_FISCAL_YEAR
    natural_fiscal_year_id: Mapped[int | None] = mapped_column(ForeignKey("fiscal_year.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="PENDING", index=True)  # PENDING|REVIEWED|REASSIGNED
    review_note: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    reviewed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)

    allocation: Mapped[TransactionAllocation] = relationship(lazy="joined")


# ---------------------------------------------------------------- attachments
class Attachment(Base):
    __tablename__ = "attachment"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    # application generated; 2.4.0 (#425): shared by every attachment record with identical content (not unique)
    storage_key: Mapped[str] = mapped_column(String(80), index=True)
    mime_type: Mapped[str] = mapped_column(String(40))
    size_bytes: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64))
    # Explicit nullable FKs (instead of a polymorphic link) preserve referential integrity (docs/07 §8).
    fiscal_year_id: Mapped[int | None] = mapped_column(ForeignKey("fiscal_year.id"), nullable=True, index=True)
    transaction_id: Mapped[int | None] = mapped_column(ForeignKey("register_transaction.id"), nullable=True, index=True)
    allocation_id: Mapped[int | None] = mapped_column(ForeignKey("transaction_allocation.id"), nullable=True, index=True)
    # v1.6.1 CR-034: a fundraiser document (flyer, permit, tally sheet). No DB-level FK (added by a later migration
    # on SQLite); the service checks the owner.
    fundraiser_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.2.0 (#325): a printed receipt or envelope of a donation not (yet) linked to a deposit
    donation_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.2.0 (#256): a year-end giving statement's kept copy (and its envelope)
    donation_statement_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.4.0 (#253): a sent invoice's PDF (every revision's stays)
    invoice_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.7.0 (#628): documentation added when resolving a reminder (never in reports; served through the reminder)
    reminder_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    removed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    removed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    uploaded_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    uploaded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    # v1.3 CR-007: APPROVAL | AUDIT_SIGNOFF | UNSPECIFIED for Fiscal Year attachments (None otherwise)
    document_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    system_generated: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.1.0 (#259): position among its owner's attachments; None = upload order (listed by COALESCE(sort_order, id))
    sort_order: Mapped[int | None] = mapped_column(Integer, nullable=True)

    __table_args__ = (Index("ix_attachment_workspace_sha256", "workspace_id", "sha256"),)   # 2.4.0 (#425)


class RequestKey(Base):
    """v1.3 CR-011: a one-time key sent with a create request; a repeat returns the original result."""
    __tablename__ = "request_key"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    key: Mapped[str] = mapped_column(String(64))
    kind: Mapped[str] = mapped_column(String(20))
    result_ids: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)

    __table_args__ = (UniqueConstraint("workspace_id", "key", name="uq_request_key_ws_key"),)


class CheckNumberAcknowledgement(Base):
    """v1.3 CR-012: check numbers (or a range) confirmed as 'not missing' with a note."""
    __tablename__ = "check_number_acknowledgement"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("bank_account.id"), index=True)
    first_number: Mapped[int] = mapped_column(Integer)
    last_number: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(String(1000))
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)


# ---------------------------------------------------------------- audit
class AuditEvent(Base):
    __tablename__ = "audit_event"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int | None] = mapped_column(ForeignKey("workspace.id"), nullable=True, index=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True, index=True)
    actor_username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # 2.0.0 (#134): the actor's real name when the event was written (later name changes don't rewrite history)
    actor_name: Mapped[str | None] = mapped_column(String(130), nullable=True)
    # 2.0.0 (#133): names of the related records when the event was written ("kind:id" -> name)
    labels: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, index=True)
    action: Mapped[str] = mapped_column(String(60), index=True)
    object_type: Mapped[str] = mapped_column(String(40))
    object_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    category: Mapped[str] = mapped_column(String(12), default="BUSINESS")  # BUSINESS | SECURITY
    before_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    after_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    source_ip: Mapped[str | None] = mapped_column(String(64), nullable=True)

    __table_args__ = (Index("ix_audit_object", "object_type", "object_id"),)


class SignatureTemplate(Base):
    """v1.4.1 CR-016: organization-wide saved wording for the audit review signature page (max 4)."""
    __tablename__ = "signature_template"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    text: Mapped[str] = mapped_column(Text)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)


class UserMfa(Base):
    """v1.4.1 CR-018: TOTP secret (encrypted with the portable key) - active and pending enrollment."""
    __tablename__ = "user_mfa"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), unique=True)
    secret_enc: Mapped[str | None] = mapped_column(String(200), nullable=True)
    enabled_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    last_step: Mapped[int | None] = mapped_column(Integer, nullable=True)  # last accepted TOTP time step (replay)
    pending_secret_enc: Mapped[str | None] = mapped_column(String(200), nullable=True)
    pending_created_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    # 2.2.0 (#327): after a reset marked as a possible compromise the next setup accepts only a newly generated key
    new_key_required: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(),
                                                   nullable=False)
    # the pending key was supplied by the user (recorded as own_key on MFA_ENROLLED / MFA_CHANGED)
    pending_own_key: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)


class MfaRecoveryCode(Base):
    """v1.4.1 CR-018: one-time recovery codes (SHA-256 of the normalized code; shown once)."""
    __tablename__ = "mfa_recovery_code"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    code_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    used_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)


class TrustedDevice(Base):
    """v1.4.1 CR-018: "trust this browser for 30 days" (SHA-256 of the cookie value)."""
    __tablename__ = "trusted_device"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    label: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    last_used_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    expires_at: Mapped[dt.datetime] = mapped_column(DateTime)
    revoked_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)


# ---------------------------------------------------------------- v1.6.0 CR-033 fundraisers
class Fundraiser(Base):
    __tablename__ = "fundraiser"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[dt.date] = mapped_column(Date, index=True)  # physical event dates (display only)
    end_date: Mapped[dt.date] = mapped_column(Date)
    filter_text: Mapped[str | None] = mapped_column(String(200), nullable=True)
    filter_regex: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    archived_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    archived_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # v1.6.4 CR-037: the fundraiser did not take place as planned (its transactions still count)
    cancelled_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    cancelled_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cancel_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # 2.1.0 (#275): stakeholder report - narrative notes (Budget Managers) and "Mark results final"
    summary_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    results_final_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    results_final_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.1.0 (#277): the same event across years ("Continues from" puts it in the previous fundraiser's series)
    series_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    continues_from_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 (#372): optional goal, compared with the net (informational only; never blocks activity)
    goal_amount_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.4.0 (#429): FUNDRAISER | EVENT (an Event hides the goal and donation receipts; required budgets differ)
    event_type: Mapped[str] = mapped_column(String(20), default="FUNDRAISER", server_default="FUNDRAISER",
                                            nullable=False)
    # 2.5.0 (#588): proceeds paid later by an outside organization (e.g. a county fair board, months after the fair).
    # Awaiting proceeds = proceeds_later and no outcome yet. Outcome RECEIVED | NONE (NONE needs a reason).
    proceeds_later: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    proceeds_payer_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    proceeds_expected_month: Mapped[str | None] = mapped_column(String(7), nullable=True)     # YYYY-MM
    proceeds_outcome: Mapped[str | None] = mapped_column(String(10), nullable=True)
    proceeds_outcome_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    proceeds_outcome_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    proceeds_outcome_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    budgets: Mapped[list["FundraiserBudget"]] = relationship(
        back_populates="fundraiser", lazy="selectin", cascade="all, delete-orphan", order_by="FundraiserBudget.id")


class FundraiserBudget(Base):
    """A budget chosen for a fundraiser: at most one INCOME and one EXPENSE budget per Fiscal Year, at most two
    Fiscal Years (adjacent). A parent budget includes all its children."""
    __tablename__ = "fundraiser_budget"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscal_year.id"))
    budget_id: Mapped[int] = mapped_column(ForeignKey("budget.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))  # INCOME | EXPENSE

    fundraiser: Mapped[Fundraiser] = relationship(back_populates="budgets")
    budget: Mapped["Budget"] = relationship(lazy="joined")

    __table_args__ = (UniqueConstraint("fundraiser_id", "fiscal_year_id", "kind", name="uq_fundraiser_budget_fy_kind"),)


# ---------------------------------------------------------------- v1.6.1 CR-034 fundraiser management
class FundraiserSeries(Base):
    """2.1.0 (#277): one fundraising event across years (e.g. "Golf Outing"). Created behind the scenes when a
    fundraiser continues an earlier one; renamed, grouped as Other or merged in the Fundraiser series list."""
    __tablename__ = "fundraiser_series"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    group_as_other: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false())
    merged_into_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class FundraiserProceedsLine(Base):
    """2.5.0 (#588): a deposit line that is an event's proceeds, received later (any Income budget, any later Fiscal
    Year). A line is the proceeds of one event at a time; it then counts only for that event. Retired, never deleted."""
    __tablename__ = "fundraiser_proceeds_line"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"), index=True)
    linked_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    linked_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)


class FundraiserSeriesResult(Base):
    """2.1.0 (#277): a year's result entered by hand (years before PennyWarden). Retired, never deleted (BR-001)."""
    __tablename__ = "fundraiser_series_result"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    series_id: Mapped[int] = mapped_column(ForeignKey("fundraiser_series.id"), index=True)
    fiscal_year_label: Mapped[str] = mapped_column(String(40))
    year: Mapped[int] = mapped_column(Integer)
    net_cents: Mapped[int] = mapped_column(BigInteger)
    income_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    expense_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # 2.3.0 (#390): an estimate (the note then says why); marked * with a footnote in reports and presentations
    estimated: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class FormerBudget(Base):
    """2.2.0 (#381): a budget from before PennyWarden - one line of the old spreadsheets (code, name and type as they were
    most recently), whose yearly figures are BudgetHistoryEntry rows. A PennyWarden budget reaches them only through an
    explicit link (Budget.continues_former_budget_id), never by code, so codes need not be unique. Reporting only.
    Corrected or retired, never deleted."""
    __tablename__ = "former_budget"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    code: Mapped[str] = mapped_column(String(20))
    name: Mapped[str] = mapped_column(String(120))
    budget_type: Mapped[str] = mapped_column(String(10))  # INCOME | EXPENSE
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class BudgetHistoryEntry(Base):
    """2.2.0 (#284, #381): a year's budgeted and actual figures of a former budget (before PennyWarden), entered by a
    Budget Manager (labelled *Entered*; reporting only - never part of actuals, registers or closure). `code`/`name`:
    what the budget was called that year when it differs (empty = the former budget's). `budget_id`: only on entries
    made before #381 (kept for the record; not read). Corrected or retired, never deleted."""
    __tablename__ = "budget_history_entry"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True, index=True)
    former_budget_id: Mapped[int | None] = mapped_column(ForeignKey("former_budget.id"), nullable=True, index=True)
    code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    fiscal_year_label: Mapped[str] = mapped_column(String(40))
    year: Mapped[int] = mapped_column(Integer)
    budgeted_cents: Mapped[int] = mapped_column(BigInteger)
    actual_cents: Mapped[int] = mapped_column(BigInteger)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    estimated: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)  # 2.3.0 (#390)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)



class BudgetInclusion(Base):
    """2.3.0 (#414): a year in which a budget's money was **included in another budget** (it had no figures of its
    own): marked by a Budget Manager on the budget's History, shown in the Budget Review as *included in ...*. On the
    earliest budget of the marked budget's line (as the #381 link). A year before PennyWarden (`year` +
    `fiscal_year_label`, included in a budget from before PennyWarden) or a Fiscal Year in PennyWarden
    (`fiscal_year_id`, included in a budget of that year). Reporting only (BR-048): no amounts. Retired, never
    deleted (BR-001)."""
    __tablename__ = "budget_inclusion"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    budget_id: Mapped[int] = mapped_column(ForeignKey("budget.id"), index=True)
    year: Mapped[int] = mapped_column(Integer)
    fiscal_year_label: Mapped[str] = mapped_column(String(40))
    fiscal_year_id: Mapped[int | None] = mapped_column(ForeignKey("fiscal_year.id"), nullable=True)
    included_former_budget_id: Mapped[int | None] = mapped_column(ForeignKey("former_budget.id"), nullable=True)
    included_budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    retired_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retired_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    retire_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

class TestingState(Base):
    """2.2.0 (#231): what a testing-mode Administrator moved that is otherwise taken from the audit log (which can't be
    changed): the time of the last successful backup, and when the reinitialize cooldown was cleared. Read only while
    the server is in testing mode."""
    __tablename__ = "testing_state"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    last_backup_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    reinitialize_cooldown_cleared_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)


class BrandingSettings(Base):
    """2.2.0 (#280): organization branding for generated reports and presentations (services/branding.py). One row per
    organization; no row = the PennyWarden palette, no logos. Organization settings (BR-003), not financial data."""
    __tablename__ = "branding_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    preset: Mapped[str] = mapped_column(String(20), default="pennywarden", server_default="pennywarden")
    source_primary: Mapped[str | None] = mapped_column(String(7), nullable=True)
    source_secondary: Mapped[str | None] = mapped_column(String(7), nullable=True)
    colors_json: Mapped[str | None] = mapped_column(Text, nullable=True)        # custom palettes: resolved colors
    footer_text: Mapped[str | None] = mapped_column(String(120), nullable=True)
    logo_full_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_full_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    logo_full_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_full_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_mark_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_mark_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    logo_mark_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_mark_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 (#386): dual branding - the dark palette (empty = the dark version of the light palette), the theme each
    # type of output uses (new setups: presentations dark; upgraded installations: both light) and dark-background logos
    dark_preset: Mapped[str | None] = mapped_column(String(20), nullable=True)
    dark_colors_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    theme_reports: Mapped[str] = mapped_column(String(5), default="LIGHT", server_default="LIGHT")
    theme_presentations: Mapped[str] = mapped_column(String(5), default="DARK", server_default="LIGHT")
    dark_logos: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false())
    logo_dark_full_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_dark_full_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    logo_dark_full_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_dark_full_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_dark_mark_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_dark_mark_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    logo_dark_mark_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_dark_mark_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.4.0 polish (#503): per slot, where the logo comes from - {"full": "ORG" | "OWN" | "NONE", ...}; a slot not
    # listed is OWN (the logo uploaded here, if any), as before
    logo_sources: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)


class ReportGrouping(Base):
    """2.3.0 (#376): how the Reports catalog is grouped - the active scheme and each customized scheme's categories
    (services/report_grouping.py). Workspace configuration, display only: it never grants access. No row = Purpose."""
    __tablename__ = "report_grouping"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    scheme: Mapped[str] = mapped_column(String(10), default="PURPOSE", server_default="PURPOSE")
    config_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)


class FundraiserFyReportNote(Base):
    """2.1.0 (#277): the Fiscal Year fundraising report's notes, remembered per Fiscal Year."""
    __tablename__ = "fundraiser_fy_report_note"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscal_year.id"), unique=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class FundraiserBucketCategory(Base):
    """2.1.0 (#278): an optional heading that groups buckets of one fundraiser (presentation only)."""
    __tablename__ = "fundraiser_bucket_category"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class FundraiserBucket(Base):
    """A sub-category of a fundraiser (e.g. food sales, raffle); holds income and expense lines by amount."""
    __tablename__ = "fundraiser_bucket"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # 2.1.0 (#278): one category or none; display order (buckets numbered in name order by migration 0039)
    category_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    display_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.2.0 (#256): the bucket holds donations - its deposits get the Donation box pre-ticked as a suggestion
    is_donation: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class FundraiserExclusion(Base):
    """A line (allocation) taken out of a fundraiser although its budget and the filter include it."""
    __tablename__ = "fundraiser_exclusion"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"))
    reason: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    __table_args__ = (UniqueConstraint("fundraiser_id", "allocation_id", name="uq_fundraiser_exclusion_line"),)


class FundraiserClassification(Base):
    """Part of a line that is not fundraiser income/expense: cash float taken out or returned."""
    __tablename__ = "fundraiser_classification"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"))
    kind: Mapped[str] = mapped_column(String(24))  # CASH_FLOAT_OUT | CASH_FLOAT_RETURNED
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    __table_args__ = (UniqueConstraint("fundraiser_id", "allocation_id", name="uq_fundraiser_classification_line"),)


class FundraiserLineContributor(Base):
    """2.1.0 (#303): the contributor shown on the fundraiser reports for the part of a line that is in no bucket (the
    "Other" lines, and every line of a fundraiser without buckets) - e.g. "Cash". Bucket parts keep their own
    (fundraiser_bucket_line.contributor_override)."""
    __tablename__ = "fundraiser_line_contributor"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fundraiser_id: Mapped[int] = mapped_column(ForeignKey("fundraiser.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"))
    contributor_override: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    __table_args__ = (UniqueConstraint("fundraiser_id", "allocation_id", name="uq_fundraiser_line_contributor"),)


class FundraiserBucketLine(Base):
    """Amount of a line assigned to a bucket (a line can be split across buckets)."""
    __tablename__ = "fundraiser_bucket_line"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bucket_id: Mapped[int] = mapped_column(ForeignKey("fundraiser_bucket.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"))
    amount_cents: Mapped[int] = mapped_column(BigInteger)   # the net (charge - less): what counts toward the line
    # 2.1.0 (#278): the full charge and a credit taken off it ("Less: pre-paid team credit"); detail only
    charge_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    less_cents: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    less_description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # 2.1.0 (#278 feedback): shown instead of the Entity as the contributor on the fundraiser reports
    contributor_override: Mapped[str | None] = mapped_column(String(120), nullable=True)
    __table_args__ = (UniqueConstraint("bucket_id", "allocation_id", name="uq_fundraiser_bucket_line"),)


# ---------------------------------------------------------------- v1.6.3 CR-036 reminders
class Reminder(Base):
    """A reminder: PERSONAL (visible to its owner only) or ORGANIZATION (all financial users + Auditors).
    It becomes a notification on (due_date - notify_days_before) and stays until resolved.
    1.6.7: an ORGANIZATION reminder can repeat (every N days/weeks/months/years, optionally until a date). Each
    occurrence is its own row; resolving one creates the next (repeat_source_id points back at the resolved one).
    Due dates are counted from repeat_anchor (the first due date) so month ends do not drift."""
    __tablename__ = "reminder"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    scope: Mapped[str] = mapped_column(String(12))
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_date: Mapped[dt.date] = mapped_column(Date, index=True)
    notify_days_before: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    link_type: Mapped[str | None] = mapped_column(String(16), nullable=True)
    link_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolved_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    resolved_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolution_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # 2.5.0 (#594): what resolved it - TRANSACTION | EVENT (no FK, like link_id); set when resolving or later
    resolution_link_type: Mapped[str | None] = mapped_column(String(16), nullable=True)
    resolution_link_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.7.0 (#625): the Links list - [{"label", "url"}], http/https only (checked in services/reminders)
    web_links: Mapped[list | None] = mapped_column(JSON, nullable=True)
    # 2.7.0 (#643): an organization reminder for one role (BUDGET_MANAGER, REGISTER_USER, BUDGET_USER, AUDITOR); None = Everyone
    assigned_role: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    repeat_every: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # DAY | WEEK | MONTH | YEAR; 2.7.0 (#642): NTH_WEEKDAY | WEEKDAYS | MONTH_END
    repeat_unit: Mapped[str | None] = mapped_column(String(16), nullable=True)
    # 2.7.0 (#642): NTH_WEEKDAY's week (1-4, -1 = last); the weekdays (bitmask, Monday = 1 ... Sunday = 64) for
    # NTH_WEEKDAY (one bit) and WEEKDAYS; end after this many occurrences; weekend occurrences move to the Friday before
    repeat_nth: Mapped[int | None] = mapped_column(Integer, nullable=True)
    repeat_weekdays: Mapped[int | None] = mapped_column(Integer, nullable=True)
    repeat_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    repeat_weekdays_only: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    repeat_until: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    repeat_anchor: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    repeat_index: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    repeat_source_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    # 2.4.0 (#551): the reminder's checklist
    tasks: Mapped[list["ReminderTask"]] = relationship(order_by="ReminderTask.seq", cascade="all, delete-orphan",
                                                       passive_deletes=True, lazy="selectin")


class ReminderTask(Base):
    """2.4.0 (#551): one task of a reminder's checklist (one level). Every reminder has one objective task, pinned
    last and named by the reminder's title; ticking it resolves the reminder. The steps before it are ticked in any
    order once the reminder is shown. A task may name a contact - a fixed entity (ENTITY) or whoever
    holds a position (POSITION, the active individuals with that position when shown) - and an app function to open
    (``function_id``: ``report:<id>`` or ``page:<name>``, labelled with the user-facing name by the UI)."""
    __tablename__ = "reminder_task"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reminder_id: Mapped[int] = mapped_column(ForeignKey("reminder.id", ondelete="CASCADE"), index=True)
    seq: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    title: Mapped[str] = mapped_column(String(200))
    done_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    done_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    contact_kind: Mapped[str | None] = mapped_column(String(8), nullable=True)   # ENTITY | POSITION
    contact_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)   # no FK, like reminder.link_id
    contact_position: Mapped[str | None] = mapped_column(String(60), nullable=True)
    function_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    # the reminder's objective: always its last task, named by the reminder's title; ticking it resolves the reminder
    is_objective: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)


class UserSecurityQuestion(Base):
    """1.8.0 (#113): one of a user's three security questions (a code from the fixed list) and its answer, hashed
    like a password after normalization (case, spaces and punctuation ignored)."""
    __tablename__ = "user_security_question"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    slot: Mapped[int] = mapped_column(Integer)  # 1..3
    question_code: Mapped[str] = mapped_column(String(40))
    answer_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "slot", name="uq_user_security_question_slot"),)


class SecurityNotice(Base):
    """1.8.0 (#113): a notice for the Administrators (account locked for an hour or more, disabled after failed
    attempts, password reset with the security questions) until one of them dismisses it."""
    __tablename__ = "security_notice"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    subject_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kind: Mapped[str] = mapped_column(String(30))  # ACCOUNT_LOCKED | ACCOUNT_DISABLED | PASSWORD_RESET
    message: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    dismissed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    dismissed_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class BackupSchedule(Base):
    """1.9.0 (#62): scheduled automatic backups - one row per workspace. Only the public key and the private key
    wrapped with the backup passphrase are stored: the server can lock a backup but not open one."""
    __tablename__ = "backup_schedule"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    frequency: Mapped[str] = mapped_column(String(10), default="DAILY")  # DAILY | WEEKLY
    weekday: Mapped[int] = mapped_column(Integer, default=0)            # 0 = Monday (WEEKLY)
    time_of_day: Mapped[str] = mapped_column(String(5), default="02:00")  # HH:MM, server local time
    destination: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    keep_daily: Mapped[int] = mapped_column(Integer, default=7)
    keep_weekly: Mapped[int] = mapped_column(Integer, default=4)
    keep_monthly: Mapped[int] = mapped_column(Integer, default=6)
    public_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    wrapped_private_key: Mapped[str | None] = mapped_column(Text, nullable=True)   # JSON (scrypt + AES-GCM)
    key_fingerprint: Mapped[str | None] = mapped_column(String(32), nullable=True)
    passphrase_set_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    next_run_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)   # UTC
    retry_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    retry_wait_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_success_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    last_failure_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    last_error: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class BudgetProjectionChoice(Base):
    """2.1.0 (#257, #261): whether a user projects a current-year budget to the Fiscal Year end (Budget Prep report,
    Planning Sheet). No row = the default (projected, unless the budget belongs to an ended or cancelled
    fundraiser). Remembered per user; a budget belongs to one Fiscal Year, so this is per Fiscal Year too."""
    __tablename__ = "budget_projection_choice"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    budget_id: Mapped[int] = mapped_column(ForeignKey("budget.id"), index=True)
    project: Mapped[bool] = mapped_column(Boolean)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "budget_id", name="uq_projection_choice_user_budget"),)


class BackupRun(Base):
    """1.9.0 (#62): one scheduled-style backup run (scheduled, retry, missed at start, or Run now). The file names of
    successful runs are what retention may delete - never any other file in the folder."""
    __tablename__ = "backup_run"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    trigger: Mapped[str] = mapped_column(String(12))   # SCHEDULED | RETRY | MISSED | RUN_NOW
    started_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    finished_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    result: Mapped[str] = mapped_column(String(10), default="RUNNING")   # RUNNING | SUCCESS | FAILED
    destination: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    key_fingerprint: Mapped[str | None] = mapped_column(String(32), nullable=True)
    error: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    deleted_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)   # removed by retention
    deleted_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)


class UpdateCheck(Base):
    """1.10.0 (#58): the update notification - one row for the installation: whether the check is on (an
    Administrator can turn it off) and the last result, kept so that restarts do not fetch again."""
    __tablename__ = "update_check"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    channel: Mapped[str | None] = mapped_column(String(10), nullable=True)      # stable | test (of the last check)
    checked_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    result_json: Mapped[str | None] = mapped_column(Text, nullable=True)        # the newer releases found
    last_error: Mapped[str | None] = mapped_column(String(300), nullable=True)
    updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


# ---------------------------------------------------------------- 2.0.0 check printing (#60)
class CheckStyle(Base):
    """2.0.0 (#156): a check style - the check stock, where each field prints on it and the ways it can be fed to the
    printer. The settings are one validated JSON document (services/checkprint/config.py). Deactivated, never
    deleted (BR-001)."""
    __tablename__ = "check_style"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    preset_key: Mapped[str | None] = mapped_column(String(40), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    config_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class CheckSigner(Base):
    """2.0.0 (#159): a signer and their signature image. The PNG is stored encrypted with the application key and can
    never be downloaded; it is only drawn into printed checks and admin test prints."""
    __tablename__ = "check_signer"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    title: Mapped[str | None] = mapped_column(String(80), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    image_ciphertext: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    image_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_uploaded_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    image_uploaded_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 (#395): one shared list of signers - the areas a signer may be used in (CHECKS, COVER_LETTERS, DONATIONS)
    areas: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)


class CheckAccount(Base):
    """2.0.0 (#156): per bank account - the check style a Register User chose for it and the sheet counter (checks
    left on the sheet in the printer). Administrators cannot see bank accounts (BR-003), so they never set this."""
    __tablename__ = "check_account"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("bank_account.id"), unique=True)
    check_style_id: Mapped[int] = mapped_column(ForeignKey("check_style.id"))
    sheet_remaining: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class CheckPrinterSetting(Base):
    """2.0.0 (#162): a user's own printer settings for one check style and feed mode, applied on top of the
    Administrator's layout (never changing it): page option, guide position and a bounded personal adjustment."""
    __tablename__ = "check_printer_setting"
    __table_args__ = (UniqueConstraint("user_id", "check_style_id", "feed_key",
                                       name="uq_check_printer_setting_user_style_feed"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    check_style_id: Mapped[int | None] = mapped_column(ForeignKey("check_style.id"), nullable=True)
    # 2.0.0 (#166): or an envelope template (check_style_id empty, feed_key "envelope")
    document_id: Mapped[int | None] = mapped_column(ForeignKey("check_document.id"), nullable=True)
    feed_key: Mapped[str] = mapped_column(String(20))
    page: Mapped[str | None] = mapped_column(String(10), nullable=True)      # LETTER | CHECK (single feed only)
    guide: Mapped[str | None] = mapped_column(String(10), nullable=True)     # CENTER | LEFT | RIGHT
    dx_mils: Mapped[int] = mapped_column(Integer, default=0)                  # thousandths of an inch, check coordinates
    dy_mils: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    # 2.1.0 (#247): on the user's letter row (feed_key "letter", no style or template): cover-letter fold marks
    # FRONT | BACK; empty = use the template's setting
    fold_marks: Mapped[str | None] = mapped_column(String(10), nullable=True)


class CheckDocument(Base):
    """2.0.0 (#165, #166): a cover letter or envelope template of the Payments module - a validated JSON settings
    document like a check style. Deactivated, never deleted (BR-001); one default per kind."""
    __tablename__ = "check_document"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))            # LETTER | ENVELOPE
    name: Mapped[str] = mapped_column(String(80))
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    config_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.0.0 #176: an optional logo for a cover letter (PNG, validated and re-encoded; not secret, so not encrypted)
    logo_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    logo_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    logo_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.2.0 (#325): the shared envelope library - the features a template is used for and the ones it is the default
    # for (comma-separated: PAYMENTS, DONATIONS). For Payments, is_default stays in step with default_for.
    features: Mapped[str | None] = mapped_column(String(60), nullable=True)
    default_for: Mapped[str | None] = mapped_column(String(60), nullable=True)


# ---------------------------------------------------------------- 2.1.0 (#312) Donations module: receipt letters
class DonationSettings(Base):
    """The organization's donation receipt setup (Administrator): EIN, mailing address and the receipt template, as
    validated JSON (services/donations.ReceiptConfig). One per workspace."""
    __tablename__ = "donation_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    config_json: Mapped[str] = mapped_column(Text)
    # 2.4.0 polish (#503): the receipt letter's and the year-end statement's own logos (used when their Logo choice
    # is "Its own logo"; PNG, validated and re-encoded)
    receipt_logo_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    receipt_logo_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    statement_logo_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    statement_logo_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Donation(Base):
    """2.2.0 (#325): a donation - the receipt's unit: one donor, one or more lines (money or items), the {DETAILS} text.
    Started on the Donations page (PAGE) or by marking a deposit's lines (DEPOSIT, `transaction_id`). Cancelled with a
    reason, never deleted."""
    __tablename__ = "donation"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    donor_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"))
    origin: Mapped[str] = mapped_column(String(10))                      # PAGE | DEPOSIT
    transaction_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(10), default="ACTIVE", server_default="ACTIVE")
    cancel_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cancelled_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    cancelled_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    # 2.3.0 (#393): the reason the details include the EIN while Include EIN on receipts is off
    ein_override_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class DonationLine(Base):
    """A line of a donation (2.2.0, #325): money or an item. A money line is received when it is linked to a deposit
    allocation (part 1: a deposit allocation marked as a donation); until then it keeps its own amount ("awaiting
    deposit"). An item is never deposited: it has an optional estimated value (not printed) and a Received box. Both
    have an optional purpose and the goods or services given in exchange (value and description)."""
    __tablename__ = "donation_line"
    __table_args__ = (UniqueConstraint("allocation_id", name="uq_donation_line_allocation"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    donation_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    kind: Mapped[str] = mapped_column(String(6), default="MONEY", server_default="MONEY")      # MONEY | ITEM
    amount_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)   # unlinked money; an item's estimate
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    item_received: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    item_no_value: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    item_no_value_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    allocation_id: Mapped[int | None] = mapped_column(ForeignKey("transaction_allocation.id"), nullable=True)
    purpose: Mapped[str | None] = mapped_column(String(200), nullable=True)
    goods_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    goods_description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # 2.1.0 (Kyle, 2026-10-22): when the donation was received, if not the deposit's date (empty = the deposit's date)
    date_received: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class DonationDetail(Base):
    """2.1.0 (Kyle, 2026-10-22): the {DETAILS} text written for one donor's receipt on one deposit (may use the
    receipt's {VARIABLES}); printed where the template has {DETAILS}."""
    __tablename__ = "donation_detail"
    __table_args__ = (UniqueConstraint("transaction_id", "donor_entity_id", name="uq_donation_detail_donor"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("register_transaction.id"))
    donor_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"))
    details: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class DonationReceipt(Base):
    """A printed donation receipt for one donor of one deposit. kind ORIGINAL (a new number), DUPLICATE (the same
    content again: the original's number) or CORRECTED (a new number replacing `replaces_id`). Never deleted; a
    voided deposit's receipts show as void."""
    __tablename__ = "donation_receipt"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    donation_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)     # 2.2.0 (#325)
    # the deposit (empty: a donation not linked to one when printed)
    transaction_id: Mapped[int | None] = mapped_column(ForeignKey("register_transaction.id"), nullable=True, index=True)
    donor_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"))
    donor_name: Mapped[str] = mapped_column(String(200))
    number: Mapped[str] = mapped_column(String(20))
    year: Mapped[int] = mapped_column(Integer)
    seq: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(10))               # ORIGINAL | DUPLICATE | CORRECTED
    replaces_id: Mapped[int | None] = mapped_column(ForeignKey("donation_receipt.id"), nullable=True)
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    goods_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    date_received: Mapped[dt.date | None] = mapped_column(Date, nullable=True)   # empty: printed blank (not received)
    allocation_ids: Mapped[str] = mapped_column(String(500))    # comma-separated, for the record
    content_sha: Mapped[str] = mapped_column(String(64))
    attachment_id: Mapped[int | None] = mapped_column(ForeignKey("attachment.id"), nullable=True)
    printed_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    printed_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 polish (0069): who signed it (empty: no signature, or printed before 2.3.0)
    signer_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class DonationStatement(Base):
    """2.2.0 (#256): a printed year-end giving statement - one donor, one calendar year, the donation lines received
    in it. Numbered per year like receipts (S-2026-0001): ORIGINAL, DUPLICATE (same content, same number) or
    CORRECTED (a new number replacing `replaces_id`). Never deleted."""
    __tablename__ = "donation_statement"
    __table_args__ = (Index("ix_donation_statement_year", "workspace_id", "year"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    donor_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"), index=True)
    donor_name: Mapped[str] = mapped_column(String(200))
    year: Mapped[int] = mapped_column(Integer)
    seq: Mapped[int] = mapped_column(Integer)
    number: Mapped[str] = mapped_column(String(20))
    kind: Mapped[str] = mapped_column(String(10))               # ORIGINAL | DUPLICATE | CORRECTED
    replaces_id: Mapped[int | None] = mapped_column(ForeignKey("donation_statement.id"), nullable=True)
    total_cents: Mapped[int] = mapped_column(BigInteger)        # money only
    goods_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    gifts: Mapped[int] = mapped_column(Integer, default=0)
    items: Mapped[int] = mapped_column(Integer, default=0)
    line_ids: Mapped[str] = mapped_column(Text, default="")     # comma-separated donation_line ids, for the record
    content_sha: Mapped[str] = mapped_column(String(64))
    attachment_id: Mapped[int | None] = mapped_column(ForeignKey("attachment.id"), nullable=True)
    printed_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    printed_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 2.3.0 polish (0069): who signed it (empty: no signature, or printed before 2.3.0)
    signer_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


# ---------------------------------------------------------------- 2.4.0 (#252): Invoices - the product catalog
class InvoiceUnitType(Base):
    """A unit a product is sold in (each, hour, month...). Maintained by Invoice Managers; retired, never deleted."""
    __tablename__ = "invoice_unit_type"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(40))
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceProductCategory(Base):
    """A product category (dues, sponsorships, event fees...). Maintained by Invoice Managers; retired, never deleted."""
    __tablename__ = "invoice_product_category"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    # 2.4.0 polish (#483): the Invoiced Income budget its products follow unless they set their own; (#486) the
    # default product code pattern ({YY}/{YYYY}, {SEQ}/{SEQ:n}) and its counters as JSON {"<year or 0>": next}
    budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True)
    code_pattern: Mapped[str | None] = mapped_column(String(40), nullable=True)
    code_counters: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceProduct(Base):
    """What the organization bills for: price, unit, category, taxable, and the Invoiced Income budget the money goes
    to. An invoice line copies its description and price (a later catalog change never alters an issued invoice).
    `is_system` marks the built-in Discount item (no budget, no price)."""
    __tablename__ = "invoice_product"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    unit_price_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    unit_type_id: Mapped[int | None] = mapped_column(ForeignKey("invoice_unit_type.id"), nullable=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("invoice_product_category.id"), nullable=True)
    taxable: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True, index=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    # 2.4.0 polish (#487): the tax group whose rates apply to this product (none = not taxed; replaces `taxable`,
    # which is kept equal to "has a group")
    tax_group_id: Mapped[int | None] = mapped_column(ForeignKey("invoice_tax_group.id"), nullable=True)
    # 2.4.0 polish (#484): the product-scope custom fields asked for on lines with this product (JSON list of ids)
    custom_field_ids: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceTaxRate(Base):
    """A sales tax rate (in thousandths of a percent: 7.25 % = 7250) and the Invoiced Income budget it is collected
    into. Kept in the catalog so the Administrator stays out of budgets (BR-003)."""
    __tablename__ = "invoice_tax_rate"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    rate_milli_pct: Mapped[int] = mapped_column(Integer)
    budget_id: Mapped[int | None] = mapped_column(ForeignKey("budget.id"), nullable=True, index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceTaxGroup(Base):
    """2.4.0 polish (#487): a named set of tax rates (e.g. Lodging = Hotel tax + State tax) a product picks; every
    rate in it applies to the product's lines. Maintained by Invoice Managers; inactivated, never deleted."""
    __tablename__ = "invoice_tax_group"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    rate_ids: Mapped[str] = mapped_column(Text, default="[]")                 # JSON list of invoice_tax_rate ids
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


# ---------------------------------------------------------------- 2.4.0 (#253): Invoices
class InvoiceSettings(Base):
    """The Administrator's module setup: numbering, default terms and notes (one row per workspace)."""
    __tablename__ = "invoice_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    number_pattern: Mapped[str] = mapped_column(String(60), default="INV-{YYYY}-{SEQ:4}")
    next_seq: Mapped[int] = mapped_column(Integer, default=1)          # one sequence, never restarts or reused
    terms_days: Mapped[int] = mapped_column(Integer, default=30)
    terms_text: Mapped[str | None] = mapped_column(String(200), nullable=True)
    default_notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    overdue_reminder_days: Mapped[int] = mapped_column(Integer, default=0, server_default="0")   # 2.4.0 (#255)
    # 2.4.0 (#539): invoice emails' Reply-To and From name (empty: the Email setup's)
    email_reply_to: Mapped[str | None] = mapped_column(String(254), nullable=True)
    email_from_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    template_json: Mapped[str | None] = mapped_column(Text, nullable=True)        # 2.4.0 (#253 part 3): PDF template
    logo_png: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    logo_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Invoice(Base):
    """A customer invoice. Its number is taken when the draft is created and never reused (BR-001); a sent invoice
    is changed by a revision (same number, -R<n>). Void and write-off have no financial or budget effect."""
    __tablename__ = "invoice"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    number: Mapped[str] = mapped_column(String(60))
    seq: Mapped[int] = mapped_column(Integer)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    customer_entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id"), index=True)
    invoice_date: Mapped[dt.date] = mapped_column(Date)
    due_date: Mapped[dt.date] = mapped_column(Date)
    terms_text: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    tax_rate_id: Mapped[int | None] = mapped_column(ForeignKey("invoice_tax_rate.id"), nullable=True)
    tax_name: Mapped[str | None] = mapped_column(String(80), nullable=True)          # copied, like line prices
    tax_rate_milli_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tax_budget_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    discount_kind: Mapped[str | None] = mapped_column(String(10), nullable=True)    # AMOUNT | PERCENT (whole invoice)
    discount_value: Mapped[int | None] = mapped_column(BigInteger, nullable=True)  # cents | thousandths of a percent
    discount_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    status: Mapped[str] = mapped_column(String(14), default="DRAFT", index=True)  # DRAFT|SENT|PARTLY_PAID|PAID|VOID|WRITTEN_OFF
    sent_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    sent_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    void_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    voided_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    voided_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    write_off_status: Mapped[str | None] = mapped_column(String(10), nullable=True)   # PENDING|APPROVED|REJECTED
    write_off_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    write_off_requested_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    write_off_requested_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    write_off_decided_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    write_off_decided_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    write_off_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    write_off_self_approved: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    custom_values: Mapped[str | None] = mapped_column(Text, nullable=True)     # 2.4.0 (#253 part 2): JSON {field id: value}
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("invoice_batch.id"), nullable=True, index=True)   # 2.4.0 (#248)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    lines: Mapped[list["InvoiceLine"]] = relationship(
        back_populates="invoice", lazy="selectin", cascade="all, delete-orphan", order_by="InvoiceLine.position")

    __table_args__ = (UniqueConstraint("workspace_id", "seq", name="uq_invoice_ws_seq"),)


class InvoiceLine(Base):
    """A line from the catalog: the product's description, price, unit, taxable flag and budget are copied when it is
    added (a catalog change never alters an issued invoice); the Invoice Manager enters the quantity and an optional
    line discount with its reason."""
    __tablename__ = "invoice_line"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoice.id"), index=True)
    position: Mapped[int] = mapped_column(Integer)
    product_id: Mapped[int] = mapped_column(ForeignKey("invoice_product.id"))
    description: Mapped[str] = mapped_column(String(1000))
    unit_type: Mapped[str | None] = mapped_column(String(40), nullable=True)
    unit_price_cents: Mapped[int] = mapped_column(BigInteger)
    quantity_milli: Mapped[int] = mapped_column(BigInteger)                  # quantity x 1000 (0.5 hour = 500)
    taxable: Mapped[bool] = mapped_column(Boolean, default=False)
    budget_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    discount_kind: Mapped[str | None] = mapped_column(String(10), nullable=True)
    discount_value: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    discount_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    custom_values: Mapped[str | None] = mapped_column(Text, nullable=True)     # 2.4.0 (#253 part 2): JSON {field id: value}
    # 2.4.0 polish (#487): the rates that apply to this line, copied from its product's tax group when the invoice
    # is saved (a draft or a new revision): JSON [{"rate_id", "name", "milli", "budget_id"}]
    taxes: Mapped[str | None] = mapped_column(Text, nullable=True)

    invoice: Mapped["Invoice"] = relationship(back_populates="lines")


class InvoiceRevision(Base):
    """A sent version of an invoice: the snapshot that was sent and its PDF (kept as the invoice's attachment)."""
    __tablename__ = "invoice_revision"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoice.id"), index=True)
    revision: Mapped[int] = mapped_column(Integer)
    number: Mapped[str] = mapped_column(String(70))
    total_cents: Mapped[int] = mapped_column(BigInteger)
    snapshot: Mapped[str] = mapped_column(Text)
    attachment_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)   # why the next revision was made
    sent_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    sent_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceCustomField(Base):
    """2.4.0 (#253 part 2): an Administrator-defined field on invoices or on their lines - text, number, date or a
    pick-list - with a required flag and a show-on-PDF flag. Retired, never deleted (values stay on old invoices)."""
    __tablename__ = "invoice_custom_field"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    level: Mapped[str] = mapped_column(String(10))            # INVOICE | LINE
    name: Mapped[str] = mapped_column(String(60))
    field_type: Mapped[str] = mapped_column(String(10))       # TEXT | NUMBER | DATE | PICKLIST
    options: Mapped[str | None] = mapped_column(Text, nullable=True)        # JSON list for a pick-list
    required: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    show_on_pdf: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa_true(), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoiceBatch(Base):
    """2.4.0 (#248): invoices created together for many customers (one draft each). A label on the invoices: each one
    stays an ordinary invoice."""
    __tablename__ = "invoice_batch"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class EmailSettings(Base):
    """2.4.0 (#249): the outgoing mail server, set by the Administrator. The password is encrypted with the application
    key, never shown again after saving (replace only) and never logged, audited or returned (BR-103/104)."""
    __tablename__ = "email_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), unique=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sa_false(), nullable=False)
    host: Mapped[str | None] = mapped_column(String(255), nullable=True)
    port: Mapped[int] = mapped_column(Integer, default=587)
    security: Mapped[str] = mapped_column(String(10), default="STARTTLS")        # STARTTLS | SSL | NONE
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    password_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    from_address: Mapped[str | None] = mapped_column(String(254), nullable=True)
    from_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reply_to: Mapped[str | None] = mapped_column(String(254), nullable=True)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class EmailLog(Base):
    """2.4.0 (#249): every email sent (or attempted) to a customer: what, to whom, by whom, when, the attachment's
    SHA-256 and the result. Never the mail server's password; the message text is kept as sent."""
    __tablename__ = "email_log"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    kind: Mapped[str] = mapped_column(String(12))                          # INVOICE | STATEMENT | TEST | RECEIPT | DONOR_STMT (#539)
    invoice_id: Mapped[int | None] = mapped_column(ForeignKey("invoice.id"), nullable=True, index=True)
    customer_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    to_address: Mapped[str] = mapped_column(String(1000))
    cc_address: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    subject: Mapped[str] = mapped_column(String(200))
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    attachment_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    attachment_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(8))                         # SENT | FAILED
    error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    sent_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    sent_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class InvoicePayment(Base):
    """2.4.0 (#254): a deposit allocation that pays an invoice (PAYMENT), its overpayment (OVERPAYMENT), or a refund
    withdrawal allocation of that overpayment (REFUND). The amount is the allocation's; only ACTIVE transactions
    count. Unlinking keeps the row (removed_at), never deletes it (BR-001)."""
    __tablename__ = "invoice_payment"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoice.id"), index=True)
    allocation_id: Mapped[int] = mapped_column(ForeignKey("transaction_allocation.id"), index=True)
    kind: Mapped[str] = mapped_column(String(12))          # PAYMENT | OVERPAYMENT | REFUND
    # 2.4.0 (#534): a payment made of the customer's credit - the invoice whose overpayment it came from
    credit_from_invoice_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    created_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    removed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    removed_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    remove_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)


# ---------------------------------------------------------------- 2.4.0 polish (#503) organization logos
class OrganizationLogo(Base):
    """The organization's logos (System/About -> General -> Organization logos): the logo, the small mark and their
    dark-background versions. Cover letters, envelopes, the invoice PDF, donation letters and Branding can each use
    them ("Organization logo"), their own upload, or none. Organization settings (BR-003), not financial data."""
    __tablename__ = "organization_logo"
    __table_args__ = (UniqueConstraint("workspace_id", "slot", name="uq_organization_logo_slot"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspace.id"), index=True)
    slot: Mapped[str] = mapped_column(String(10))                 # full | mark | dark_full | dark_mark
    png: Mapped[bytes] = mapped_column(LargeBinary)
    sha256: Mapped[str] = mapped_column(String(64))
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    updated_by_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
