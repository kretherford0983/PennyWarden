import { useEffect, useState, type FormEvent } from "react";
import { api, type ApiWarning } from "../api";
import { ErrorBox, Field, GuardedForm, Modal, useConfirmable } from "../components";

// 2.7.0 (#698, BR-FY-EDIT-001): PennyWarden adds FY itself; the server drops a typed one the same way
export const dropFyPrefix = (v: string) => v.replace(/^\s*(?:FY[\s-]*)+/i, "").trim();

export interface FyFields { identifier: string; start_date: string; end_date: string }

/** The identifier and dates of a Fiscal Year, with the gap / overlap warnings, shared by New and Edit. */
export function FyIdentityFields({ value, onChange, warnings }: { value: FyFields; onChange: (v: Partial<FyFields>) => void; warnings: ApiWarning[] }) {
  return (
    <>
      <Field label="Identifier" hint={`Displayed as FY${dropFyPrefix(value.identifier).toUpperCase() || "…"}`}>
        <input required maxLength={40} value={value.identifier} onChange={(e) => onChange({ identifier: e.target.value })} />
      </Field>
      <div className="row">
        <Field label="Start date"><input required type="date" value={value.start_date} onChange={(e) => onChange({ start_date: e.target.value })} /></Field>
        <Field label="End date"><input required type="date" value={value.end_date} onChange={(e) => onChange({ end_date: e.target.value })} /></Field>
      </div>
      {warnings.map((w) => <div key={w.code} className="alert warn" role="alert"><strong>{w.message}</strong></div>)}
    </>
  );
}

/** Gap / overlap warnings while the dates are typed; `fyId` is the year being edited (it can't overlap itself). */
export function useContinuity(start: string, end: string, fyId?: number): ApiWarning[] {
  const [warnings, setWarnings] = useState<ApiWarning[]>([]);
  useEffect(() => {
    if (!start || !end) return;
    let current = true;
    api.post<{ warnings: ApiWarning[] }>("/api/fiscal-years/continuity-check", { start_date: start, end_date: end, fiscal_year_id: fyId ?? null })
      .then((r) => { if (current) setWarnings(r.warnings); }, () => { if (current) setWarnings([]); });
    return () => { current = false; };
  }, [start, end, fyId]);
  return warnings;
}

/** 2.7.0 (#698): correct a Draft year's identifier and dates; approval locks them. */
export function EditFy({ fy, onClose, onDone }: { fy: FyFields & { id: number; display_name: string }; onClose: () => void; onDone: () => void }) {
  const [f, setF] = useState<FyFields>({ identifier: fy.identifier, start_date: fy.start_date, end_date: fy.end_date });
  const [err, setErr] = useState<unknown>(null);
  const { run, dialog } = useConfirmable();
  const datesChanged = f.start_date !== fy.start_date || f.end_date !== fy.end_date;
  const warnings = useContinuity(f.start_date, f.end_date, fy.id);
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {
      const saved = await run((confirmations) => api.patch(`/api/fiscal-years/${fy.id}`, { ...f, confirmations }));
      if (saved) onDone();
    } catch (x) { setErr(x); }
  };
  return (
    <Modal title={`Edit ${fy.display_name}`} onClose={onClose}>
      <GuardedForm onSubmit={submit}>
        <ErrorBox error={err} />
        <FyIdentityFields value={f} onChange={(v) => setF({ ...f, ...v })} warnings={datesChanged ? warnings : []} />
        <p className="hint">The identifier and dates can be changed until the Fiscal Year is approved.</p>
        <div className="actions"><button type="button" onClick={onClose}>Cancel</button><button className="primary" type="submit">Save changes</button></div>
      </GuardedForm>
      {dialog}
    </Modal>
  );
}
