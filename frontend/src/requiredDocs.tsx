/** 2.7.0 (#673): Required documentation - which documentation and closing checks block approval and closing.
 *  Used on System/About -> General and on the setup screens (BR-REQDOC-001..006). */
import { useEffect, useState, type FormEvent } from "react";
import { api } from "./api";
import { ErrorBox, Field, GuardedForm, Modal } from "./components";

export type RequiredDocs = { require_approval_document: boolean; require_audit_signoff: boolean; require_cleared_to_close: boolean };
export const REQUIRED_DEFAULTS: RequiredDocs = { require_approval_document: true, require_audit_signoff: true, require_cleared_to_close: true };
export const CONFIRM_TEXT = "ALLOW UNCLEARED";

/** The organization's settings, for anyone signed in (the Fiscal Year page's hints follow them). null while loading. */
export function useRequiredDocs(): RequiredDocs | null {
  const [s, setS] = useState<RequiredDocs | null>(null);
  useEffect(() => { api.get("/api/system/required-documentation").then(setS, () => setS(REQUIRED_DEFAULTS)); }, []);
  return s;
}

/** BR-REQDOC-006: a strong warning, then the confirmation text must be typed before the button works. */
export function UnclearedConfirm({ onConfirm, onCancel }: { onConfirm: (text: string) => void; onCancel: () => void }) {
  const [typed, setTyped] = useState("");
  const ok = typed.trim().toUpperCase() === CONFIRM_TEXT;
  const submit = (e: FormEvent) => { e.preventDefault(); if (ok) onConfirm(typed.trim()); };
  return (
    <Modal title="Allow closing with uncleared transactions?" onClose={onCancel}>
      <GuardedForm onSubmit={submit}>
        <div className="alert error" role="alert">
          <p><b>We strongly recommend leaving this checked.</b> Requiring every transaction to be cleared before a Fiscal Year
            is closed makes sure each payment and deposit has reached the bank and is accounted for.</p>
          <p>Unchecked, a Fiscal Year can be closed while some of its transactions have not cleared. They are listed as a
            warning, the closing records them, and only their Clear/Post Date can be set after closing.</p>
        </div>
        <Field label={`Type ${CONFIRM_TEXT} to confirm`}>
          <input value={typed} autoComplete="off" spellCheck={false} onChange={(e) => setTyped(e.target.value)} data-testid="uncleared-confirm-text" />
        </Field>
        <div className="actions">
          <button type="button" className="primary" onClick={onCancel}>Keep it required</button>
          <button type="submit" className="danger" disabled={!ok}>Allow uncleared transactions</button>
        </div>
      </GuardedForm>
    </Modal>
  );
}

/** The two groups of checkboxes. Unchecking Uncleared Transactions opens the confirmation first; onChange gets the
 *  confirmation text when it was typed. */
export function RequiredDocsChecks({ value, onChange, disabled }: {
  value: RequiredDocs; onChange: (next: RequiredDocs, confirmText?: string) => void; disabled?: boolean;
}) {
  const [asking, setAsking] = useState(false);
  const set = (k: keyof RequiredDocs) => (e: React.ChangeEvent<HTMLInputElement>) => {
    if (k === "require_cleared_to_close" && !e.target.checked) { setAsking(true); return; }
    onChange({ ...value, [k]: e.target.checked });
  };
  return (
    <>
      <fieldset className="keep" disabled={disabled}>
        <legend><b>Budget Approval</b></legend>
        <label className="check"><input type="checkbox" checked={value.require_approval_document} onChange={set("require_approval_document")} /> Audit Approval Documentation</label>
        <p className="hint">An approval document (for example the signed approval or meeting minutes), or the Fiscal Year's
          "no approval document" mark, is required to approve a Fiscal Year. Unchecked, approving without one only warns.</p>
      </fieldset>
      <fieldset className="keep" disabled={disabled}>
        <legend><b>Fiscal Year Closure</b></legend>
        <label className="check"><input type="checkbox" checked={value.require_audit_signoff} onChange={set("require_audit_signoff")} /> Audit Signoff</label>
        <p className="hint">An Audit Signoff document is required to close a Fiscal Year. Unchecked, closing without one only warns.</p>
        <label className="check"><input type="checkbox" checked={value.require_cleared_to_close} onChange={set("require_cleared_to_close")} /> Uncleared Transactions</label>
        <p className="hint">Every transaction must be cleared before a Fiscal Year is closed. Unchecked, closing with uncleared
          transactions only warns; their Clear/Post Date can still be set afterwards.</p>
      </fieldset>
      <p className="hint">Checked works as it always has. A Fiscal Year approved or closed without a requirement records it,
        and its page and Close report say so.</p>
      {asking ? <UnclearedConfirm onCancel={() => setAsking(false)}
        onConfirm={(text) => { setAsking(false); onChange({ ...value, require_cleared_to_close: false }, text); }} /> : null}
    </>
  );
}

/** System/About -> General: saved as soon as a box changes, and audited. */
export function RequiredDocsPanel() {
  const [s, setS] = useState<RequiredDocs | null>(null);
  const [err, setErr] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);
  useEffect(() => { api.get("/api/system/required-documentation").then(setS, setErr); }, []);
  const save = async (next: RequiredDocs, confirmText?: string) => {
    setErr(null); setSaved(false);
    try { setS(await api.put("/api/system/required-documentation", { ...next, confirm_text: confirmText ?? null })); setSaved(true); }
    catch (x) { setErr(x); }
  };
  return (
    <section className="card" aria-labelledby="reqdocs-h" data-testid="required-docs">
      <h2 id="reqdocs-h">Required documentation</h2>
      <p className="hint">What must be in place before a Fiscal Year can be approved or closed. For a small organization without
        an audit body, a requirement can be turned off: it then becomes a warning.</p>
      <ErrorBox error={err} />
      {s ? <RequiredDocsChecks value={s} onChange={save} /> : null}
      {saved ? <p className="hint" role="status">Saved.</p> : null}
    </section>
  );
}

/** Read-only, for everyone else on the General tab. */
export function RequiredDocsStatus() {
  const s = useRequiredDocs();
  if (!s) return null;
  const word = (on: boolean) => (on ? "Required" : <span className="muted">Not required (warning only)</span>);
  return (
    <section className="card" aria-labelledby="reqdocs-h">
      <h2 id="reqdocs-h">Required documentation</h2>
      <dl className="dl">
        <dt>Budget Approval: Audit Approval Documentation</dt><dd>{word(s.require_approval_document)}</dd>
        <dt>Fiscal Year Closure: Audit Signoff</dt><dd>{word(s.require_audit_signoff)}</dd>
        <dt>Fiscal Year Closure: Uncleared Transactions</dt><dd>{word(s.require_cleared_to_close)}</dd>
      </dl>
      <p className="hint">Set by an Administrator.</p>
    </section>
  );
}

