import { useEffect, useState } from "react";
import { api, money } from "../api";
import { Attachments, ErrorBox, Field, FyStatus, GrossBudgetNote, Loading, Modal } from "../components";
import { useMe } from "../App";
import { Link } from "../router";
import { BudgetSection } from "./BudgetTable";
import { EditFy } from "./FiscalYearForm";
import { useRequiredDocs, type RequiredDocs } from "../requiredDocs";

export default function FiscalYearDetail({ id }: { id: number }) {
  const { can } = useMe();
  const [d, setD] = useState<any>(null);
  const [err, setErr] = useState<unknown>(null);
  const [dlg, setDlg] = useState<"edit" | "approve" | "finalize" | "reopen" | "close" | null>(null);
  const req = useRequiredDocs();   // 2.7.0 (#673): what this organization requires
  const load = () => api.get(`/api/fiscal-years/${id}`).then(setD, setErr);
  useEffect(() => {
    setD(null);
    load();
  }, [id]);
  if (!d) return <><ErrorBox error={err} />{err ? null : <Loading />}</>;
  const manage = can("fiscal_year.manage");
  const b = d.budgets;
  const showOutside = [...b.income, ...b.expense].some((r: any) => Number(r.outside_fiscal_year) !== 0);
  return (
    <div>
      <p><Link to="/fiscal-years">← Fiscal Years</Link></p>
      <div className="page-head">
        <h1>{d.display_name} <FyStatus status={d.status} finalized={d.finalized} /></h1>
        {manage && d.status === "DRAFT" ? <button onClick={() => setDlg("edit")}>Edit…</button> : null}
        {manage && d.status === "DRAFT" ? <button className="primary" onClick={() => setDlg("approve")}>Approve…</button> : null}
        {/* 2.7.1 (#729): final for the reports before the year can be closed */}
        {manage && d.status === "APPROVED" && !d.finalized ? <button onClick={() => setDlg("finalize")}>Finalize for Reporting…</button> : null}
        {manage && d.finalized ? <button onClick={() => setDlg("reopen")}>Reopen for changes…</button> : null}
        {manage && d.status === "APPROVED" ? <button className="primary" onClick={() => setDlg("close")}>Close Fiscal Year…</button> : null}
        {can("budget.manage") && d.status !== "CLOSED" && !d.finalized ? <Link to={`/budgets?fiscal_year_id=${d.id}`}>Edit budgets</Link> : null}
      </div>
      <ErrorBox error={err} />
      <dl className="dl">
        <dt>Dates</dt><dd>{d.start_date} – {d.end_date}</dd>
        <dt>Quarters</dt><dd>{b.quarters.map((q: any) => `${q.name}: ${q.start_date} – ${q.end_date}`).join(" · ")}</dd>
        <dt>Created</dt><dd>{d.created_at?.replace("T", " ").slice(0, 16)}</dd>
        <dt>Approved</dt><dd>{d.approved_at ? d.approved_at.replace("T", " ").slice(0, 16) : "—"}</dd>
        <dt>Finalized for reporting</dt><dd>{d.finalized_at ? d.finalized_at.replace("T", " ").slice(0, 16) : "—"}</dd>
        <dt>Closed</dt><dd>{d.closed_at ? d.closed_at.replace("T", " ").slice(0, 16) : "—"}</dd>
        {d.exception_confirmed ? <><dt>Confirmed exceptions</dt><dd>{d.exception_confirmed}</dd></> : null}
      </dl>
      {/* 2.7.0 (#673, BR-REQDOC-003): approved / closed without a requirement the organization had turned off */}
      {[...(d.approved_relaxed || []), ...(d.closed_relaxed || [])].length ? (
        <div className="alert warn" role="note" data-testid="fy-relaxed">
          <ul>{[...(d.approved_relaxed || []), ...(d.closed_relaxed || [])].map((x: string) => <li key={x}>{x}</li>)}</ul>
        </div>
      ) : null}
      {d.finalized ? <div className="alert info" data-testid="fy-finalized">This Fiscal Year is finalized for reporting: its reports are final, and nothing that changes their figures can be saved. Notes, descriptions, entities, clear dates and attachments can still be updated.</div> : null}
      <Finalizations f={d.finalization} />
      {d.balance_changes_after_close?.length ? (
        <section className="alert warn" data-testid="balance-changed-after-close">
          <strong>Balance changed after close</strong>
          <p className="hint">These non-register account balances were changed by a Budget Admin after this Fiscal Year was closed (it was closed with the earlier balance).</p>
          <ul>
            {d.balance_changes_after_close.map((c: any) => (
              <li key={c.id}>
                {c.changed_at.slice(0, 16).replace("T", " ")} UTC by {c.changed_by || "?"} — {c.account}:{" "}
                {c.action === "ADD" ? <>added {money(c.after?.balance)} as of {c.after?.as_of_date}</>
                  : c.action === "CORRECT" ? <>corrected {money(c.before?.balance)} as of {c.before?.as_of_date} → {money(c.after?.balance)} as of {c.after?.as_of_date}</>
                  : <>retired {money(c.before?.balance)} as of {c.before?.as_of_date}</>}. Reason: {c.reason}
              </li>
            ))}
          </ul>
        </section>
      ) : null}
      <BudgetSection title="Income" rows={b.income} summary={b.income_summary} fyStatus="CLOSED" showOutside={showOutside} />
      <BudgetSection title="Expense" rows={b.expense} summary={b.expense_summary} fyStatus="CLOSED" showOutside={showOutside} />
      <GrossBudgetNote />
      {d.status !== "CLOSED" ? <Closure c={d.closure} /> : null}
      <DocumentationReview fyId={d.id} />
      <FyDocuments fy={d} manage={manage} req={req} onChanged={load} />
      {dlg === "edit" ? <EditFy fy={d} onClose={() => setDlg(null)} onDone={() => { setDlg(null); load(); }} /> : null}
      {dlg === "approve" ? <Approve fy={d} req={req} onClose={() => setDlg(null)} onDone={() => { setDlg(null); load(); }} /> : null}
      {dlg === "finalize" ? <Finalize fy={d} onClose={() => setDlg(null)} onDone={() => { setDlg(null); load(); }} /> : null}
      {dlg === "reopen" ? <Reopen fy={d} onClose={() => setDlg(null)} onDone={() => { setDlg(null); load(); }} /> : null}
      {dlg === "close" ? <Close fy={d} onClose={() => setDlg(null)} onDone={() => { setDlg(null); load(); }} /> : null}
    </div>
  );
}

// v1.2 CR-005: documentation review (warnings only - never blocks approval or closure)
function DocumentationReview({ fyId }: { fyId: number }) {
  const [items, setItems] = useState<any[] | null>(null);
  useEffect(() => { api.get(`/api/fiscal-years/${fyId}/documentation-review`).then((r) => setItems(r.items), () => setItems([])); }, [fyId]);
  if (!items) return null;
  return (
    <section className="card">
      <h3>Documentation review <span className="muted">(warnings – not a closure blocker)</span></h3>
      {items.length ? <p className="hint">Click a transaction number to open it in the Register, where a document can be attached.</p> : null}
      {items.length === 0 ? <p className="ok-text">All transactions affecting this Fiscal Year have supporting attachments or a stated reason for having none.</p> : (
        <table className="table compact">
          <thead><tr><th>Txn #</th><th>Date</th><th>Account</th><th>Type</th><th>Entity / description</th><th className="num">Amount</th><th>Warning</th></tr></thead>
          <tbody>
            {items.map((i) => (
              <tr key={i.transaction_id}>
                <td><Link to={`/register?account=${i.bank_account.id}&txn=${i.transaction_id}`} title="Open this transaction in the Register" aria-label={`Open transaction ${i.transaction_id} in the Register`}>{i.transaction_id}</Link></td><td>{i.transaction_date}</td><td>{i.bank_account.label}</td>
                <td>{i.is_transfer ? "Transfer" : i.transaction_type.charAt(0) + i.transaction_type.slice(1).toLowerCase()}{i.is_split ? " (split)" : ""}</td>
                <td>{i.entity?.display_name || i.description || ""}</td><td className="num">{money(i.total)}</td>
                <td>{i.category === "NO_ATTACHMENT_MARKED"
                  ? <><span className="badge grey">No attachment – no reason given</span></>
                  : <><span className="badge yellow">Missing attachment</span>{i.is_split && i.allocations_without_documentation.length ? ` ${i.allocations_without_documentation.length} of ${i.allocation_count} allocations undocumented` : ""}</>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

// 2.7.1 (#729): each time the year was finalized or reopened, and what changed since the first time
const when = (iso: string) => `${iso.replace("T", " ").slice(0, 16)} UTC`;

function Finalizations({ f }: { f: any }) {
  if (!f?.history.some((h: any) => h.reopened_at)) return null;
  const kinds: Record<string, string> = { TRANSACTION: "Transaction", BUDGET: "Budget", BALANCE: "Account", EVENT: "Event" };
  return (
    <section className="card" data-testid="fy-finalizations">
      <h3>Changes since finalized</h3>
      <ul>
        {f.history.map((h: any) => (
          <li key={h.id}>Finalized {when(h.finalized_at)} by {h.finalized_by || "?"}
            {h.reopened_at ? <>; reopened {when(h.reopened_at)} by {h.reopened_by || "?"}: {h.reason}</> : null}</li>
        ))}
      </ul>
      {!f.changes ? <p className="hint">No figure has changed since the year was first finalized.</p> : (
        <>
          <p className="hint">These changes are listed in the year's reports, with the totals before and after.</p>
          <table className="table compact">
            <thead><tr><th>What</th><th>Date</th><th>Change</th><th className="num">Effect on cash</th></tr></thead>
            <tbody>
              {f.changes.groups.flatMap((g: any) => g.items.map((i: any, n: number) => (
                <tr key={`${g.reopened_at}-${n}`}>
                  <td>{kinds[i.kind]} {i.ref} {i.title}</td><td>{i.date || ""}</td><td>{i.change}. {i.details.join("; ")}</td>
                  <td className="num">{i.effect === null ? "" : money((i.effect / 100).toFixed(2))}</td>
                </tr>
              )))}
            </tbody>
          </table>
        </>
      )}
    </section>
  );
}

function Finalize({ fy, onClose, onDone }: any) {
  const [ok, setOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const c = fy.finalization.check;
  const go = async () => {
    if (busy) return;
    setBusy(true);
    try { await api.post(`/api/fiscal-years/${fy.id}/finalize`, { confirm: true }); onDone(); } catch (e) { setErr(e); } finally { setBusy(false); }
  };
  return (
    <Modal title={`Finalize ${fy.display_name} for reporting`} onClose={onClose}>
      <ErrorBox error={err} />
      <p>Use this when the year is complete but can't be closed yet, for example while the audit is still to come. Its reports
        are then final instead of Preliminary.</p>
      <ul>
        <li><b>Locked:</b> no new transactions, and no changes to amounts, budgets, dates, types, check numbers or invoice numbers.</li>
        <li><b>Still open:</b> notes, descriptions, entities, clear dates, attachments and the year's documents.</li>
        <li><b>If something must change,</b> a Budget Manager can reopen the year with a reason. Later reports list what changed.</li>
      </ul>
      {c.blockers.length ? <ul className="blockers">{c.blockers.map((b: any) => <li key={b.code}><span className="badge red">Blocker</span> {b.message}</li>)}</ul> : null}
      {c.warnings.length ? <ul>{c.warnings.map((w: any) => <li key={w.code}><span className="badge yellow">Warning</span> {w.message}</li>)}</ul> : null}
      <label className="check"><input type="checkbox" checked={ok} onChange={(e) => setOk(e.target.checked)} /> Everything that belongs in {fy.display_name} has been recorded.</label>
      <div className="actions"><button onClick={onClose}>Cancel</button><button className="primary" disabled={!ok || busy || !c.can_finalize} onClick={go}>{busy ? "Saving…" : "Finalize for Reporting"}</button></div>
    </Modal>
  );
}

function Reopen({ fy, onClose, onDone }: any) {
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const go = async () => {
    if (busy) return;
    setBusy(true);
    try { await api.post(`/api/fiscal-years/${fy.id}/reopen`, { reason }); onDone(); } catch (e) { setErr(e); } finally { setBusy(false); }
  };
  return (
    <Modal title={`Reopen ${fy.display_name} for changes`} onClose={onClose}>
      <ErrorBox error={err} />
      <div className="alert warn">The year's transactions can be changed again, and its Annual report is marked Preliminary until you finalize it
        again. Every changed figure is listed in later reports, together with this reason.</div>
      <Field label="Reason"><input required maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g. Check 1042 was recorded for the wrong amount" /></Field>
      <div className="actions"><button onClick={onClose}>Cancel</button><button className="primary" disabled={!reason.trim() || busy} onClick={go}>{busy ? "Saving…" : "Reopen for changes"}</button></div>
    </Modal>
  );
}

function Closure({ c }: { c: any }) {
  return (
    <section className="card">
      <h3>Closure readiness</h3>
      {c.blockers.length ? (
        <ul className="blockers">{c.blockers.map((b: any) => <li key={b.code}><span className="badge red">Blocker</span> {b.message}</li>)}</ul>
      ) : <p className="ok-text">No closure blockers.</p>}
      {c.warnings.length ? <ul>{c.warnings.map((w: any) => <li key={w.code}><span className="badge yellow">Warning</span> {w.message}</li>)}</ul> : null}
    </section>
  );
}

// v1.3 CR-007: typed Fiscal Year documents. Approval document: required before approving (or the "no approval
// document" mark). Audit Signoff: required to close. Other documents: no effect. Close report: system generated.
function FyDocuments({ fy, manage, req, onChanged }: { fy: any; manage: boolean; req: RequiredDocs | null; onChanged: () => void }) {
  const [k, setK] = useState(0);
  const [markDlg, setMarkDlg] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const open = fy.status !== "CLOSED";
  const counts = fy.document_counts || {};
  const changed = () => { setK((x) => x + 1); onChanged(); };
  const unmark = async () => {
    try { await api.post(`/api/fiscal-years/${fy.id}/approval-no-attachment`, { no_attachment: false }); changed(); } catch (e) { setErr(e); }
  };
  const common = { ownerType: "fiscal_year" as const, ownerId: fy.id, canUpload: manage, canRemove: manage && open, canRetype: manage && open, reloadKey: k, onChanged: changed };
  return (
    <section className="card fy-docs">
      <h2>Fiscal Year documents</h2>
      <ErrorBox error={err} />
      <Attachments {...common} documentTypes={["APPROVAL"]} title="Approval document"
        hint={!req ? null : req.require_approval_document
          ? <p className="hint">Required before the Fiscal Year can be approved: the record that the budget was reviewed and approved (signed approval, meeting minutes, …).</p>
          : <p className="hint" data-testid="approval-not-required">Not required (organization setting).</p>} />
      {!counts.APPROVAL ? (
        <div className={fy.approval_no_attachment ? "alert warn" : ""}>
          <label className="check">
            <input type="checkbox" checked={!!fy.approval_no_attachment} disabled={!manage || !open}
              onChange={(e) => (e.target.checked ? setMarkDlg(true) : unmark())} />
            No approval document — this organization does not produce one
          </label>
          {fy.approval_no_attachment ? <p>Marked{fy.approval_no_attachment_reason ? `: ${fy.approval_no_attachment_reason}` : ""}. This is listed as a warning in the Fiscal Year review. Uploading an approval document removes the mark.</p> : null}
        </div>
      ) : null}
      <Attachments {...common} documentTypes={["AUDIT_SIGNOFF"]} title="Audit Signoff"
        hint={!req ? null : req.require_audit_signoff
          ? <p className="hint">Required to close the Fiscal Year: signoff that the audit review is complete and the year may be closed.</p>
          : <p className="hint" data-testid="signoff-not-required">Not required (organization setting).</p>} />
      <Attachments {...common} documentTypes={["UNSPECIFIED"]} title="Other documents" canReorder={common.canRemove} />
      {!open || counts.CLOSE_REPORT ? <Attachments {...common} canUpload={false} canRemove={false} canRetype={false} documentTypes={["CLOSE_REPORT"]} title="Close report" /> : null}
      {markDlg ? <ApprovalMark fy={fy} onClose={() => setMarkDlg(false)} onDone={() => { setMarkDlg(false); changed(); }} /> : null}
    </section>
  );
}

function ApprovalMark({ fy, onClose, onDone }: any) {
  const [reason, setReason] = useState("");
  const [ok, setOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const go = async () => {
    if (busy) return;
    setBusy(true);
    try { await api.post(`/api/fiscal-years/${fy.id}/approval-no-attachment`, { no_attachment: true, reason: reason || null }); onDone(); }
    catch (e) { setErr(e); } finally { setBusy(false); }
  };
  return (
    <Modal title="No approval document?" onClose={onClose}>
      <ErrorBox error={err} />
      <div className="alert error" role="alert">
        <strong>The budget approval should be documented.</strong> Auditors normally expect evidence that the budget was
        reviewed and approved by whoever is responsible (signed approval, minutes of the meeting where it was voted, …).
        Only use this when your organization genuinely does not produce such a document. The Fiscal Year will be
        flagged with a warning in the Fiscal Year review and the Close report.
      </div>
      <Field label="Reason (optional)"><input maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g. Budget approved verbally at the annual meeting" /></Field>
      <label className="check"><input type="checkbox" checked={ok} onChange={(e) => setOk(e.target.checked)} /> I understand and confirm there is no approval document.</label>
      <div className="actions"><button onClick={onClose}>Cancel</button><button className="primary danger" disabled={!ok || busy} onClick={go}>Mark as no approval document</button></div>
    </Modal>
  );
}

function Approve({ fy, req, onClose, onDone }: any) {
  const [ok, setOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const hasDoc = !!(fy.document_counts || {}).APPROVAL;
  const notRequired = req && !req.require_approval_document;     // 2.7.0 (#673, BR-REQDOC-002)
  const missing = !hasDoc && !fy.approval_no_attachment;
  const go = async () => {
    if (busy) return;
    setBusy(true);
    try { await api.post(`/api/fiscal-years/${fy.id}/approve`, { confirm_irreversible: true }); onDone(); } catch (e) { setErr(e); } finally { setBusy(false); }
  };
  return (
    <Modal title={`Approve ${fy.display_name}`} onClose={onClose}>
      <ErrorBox error={err} />
      {missing && notRequired ? (
        <div className="alert warn" role="alert">No approval document is attached. Your organization's settings don't require one, so
          you can approve without it; the approval records that it was made without one.</div>
      ) : missing ? (
        <div className="alert error" role="alert">Attach the Approval document (under Fiscal Year documents) — or mark that your organization produces none — before approving.</div>
      ) : null}
      {!hasDoc && fy.approval_no_attachment ? <div className="alert warn" role="alert">No approval document: this Fiscal Year is marked as having none. It will be listed as a warning in the Fiscal Year review.</div> : null}
      <div className="alert warn">Approval is irreversible and locks all active budgets. Amendments later require an explicit, audited unlock.</div>
      <label className="check"><input type="checkbox" checked={ok} onChange={(e) => setOk(e.target.checked)} /> I understand approval cannot be reversed.</label>
      <div className="actions"><button onClick={onClose}>Cancel</button><button className="primary" disabled={!ok || busy || (missing && !notRequired)} onClick={go}>{busy ? "Saving…" : "Approve"}</button></div>
    </Modal>
  );
}

function Close({ fy, onClose, onDone }: any) {
  const [ok, setOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<unknown>(null);
  const go = async () => {
    if (busy) return;
    setBusy(true);
    try { await api.post(`/api/fiscal-years/${fy.id}/close`, { confirm_reviewed: true }); onDone(); } catch (e) { setErr(e); } finally { setBusy(false); }
  };
  return (
    <Modal title={`Close ${fy.display_name}`} onClose={onClose}>
      <ErrorBox error={err} />
      <Closure c={fy.closure} />
      <div className="alert warn">Closure is irreversible. Budgets and allocations of a Closed Fiscal Year become immutable. The Fiscal Year Close report is generated and kept with the Fiscal Year documents.</div>
      <label className="check"><input type="checkbox" checked={ok} onChange={(e) => setOk(e.target.checked)} /> I confirm this Fiscal Year has been reviewed and is approved for closure.</label>
      <div className="actions"><button onClick={onClose}>Cancel</button><button className="primary danger" disabled={!ok || busy || !fy.closure.can_close} onClick={go}>{busy ? "Closing… (creating the Close report)" : "Close Fiscal Year"}</button></div>
    </Modal>
  );
}
