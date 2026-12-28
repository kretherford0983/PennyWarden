// v1.6.3 CR-036: reminders and notifications. Personal reminders are private; organization reminders are shared.
import { useEffect, useRef, useState, type FormEvent } from "react";
import { api, todayIso } from "../api";
import { ErrorBox, Field, GuardedForm, Loading, Modal, RowMenu, useAttachmentUpload } from "../components";
import { Link } from "../router";
import { useMe } from "../App";
import { TaskEditor, TaskList, TasksDialog, draftsOf, tasksBody, type TaskDraft } from "./ReminderTasks";
import { ExternalLink, Linkify } from "../linkify";

type View = "due" | "soon" | "upcoming" | "resolved";   // 2.7.0 (#641): soon = Upcoming, upcoming = Scheduled
export const REMINDERS_CHANGED = "fm:reminders-changed"; // the bell in the top bar listens for this

export function ReminderItem({ r, onResolve, onReopen, onEdit, onDelete, onEditTasks, onEditDetails, onAttach, onChanged, collapsible }: {
  r: any; onResolve?: (r: any) => void; onReopen?: (r: any) => void; onEdit?: (r: any) => void; onDelete?: (r: any) => void;
  onEditTasks?: (r: any) => void; onChanged?: () => void;   // 2.4.0 (#551)
  onEditDetails?: (r: any) => void;                         // 2.7.0 (#627)
  onAttach?: (r: any) => void;                              // 2.7.0 (#628)
  collapsible?: boolean;   // 2.4.0 polish: the dashboard starts a reminder with steps collapsed
}) {
  const [open, setOpen] = useState(false);
  // build 13: the item's own flags come from the server; during maintenance mode nobody but an Administrator may act
  const { paused } = useMe();
  if (paused) { onResolve = onReopen = onEdit = onDelete = onEditTasks = onEditDetails = onAttach = undefined; r = { ...r, can_tick: false, can_untick: false }; }
  // only a reminder with steps collapses (to its title, due line and progress); one without steps is always shown in full
  const folds = !!collapsible && (r.tasks || []).some((t: any) => !t.objective);
  const shut = folds && !open;
  return (
    <li className={`reminder reminder-${r.state.toLowerCase()}`} data-testid="reminder">
      <div className="reminder-main">
        <div className="reminder-title">
          {folds ? (
            <button type="button" className="small reminder-toggle" aria-expanded={open} data-testid="reminder-toggle"
                    aria-label={`${open ? "Hide" : "Show"} the steps of ${r.title}`} title={open ? "Hide the steps" : "Show the steps"}
                    onClick={() => setOpen(!open)}>{open ? "▾" : "▸"}</button>
          ) : null}
          <b>{r.title}</b>{" "}
          <span className={`pill ${r.scope === "ORGANIZATION" ? "pill-approved" : ""}`}>{r.scope === "ORGANIZATION" ? "Organization" : "Personal"}</span>
          {/* 2.7.0 (#643): assigned to one role */}
          {r.assigned_label ? <>{" "}<span className="pill" data-testid="reminder-assigned">For {r.assigned_label}</span></> : null}
          {r.overdue_days > 0 ? <span className="badge red">{r.overdue_days} day{r.overdue_days === 1 ? "" : "s"} overdue</span> : null}
        </div>
        <div className="muted">
          Due {r.due_date}{(r.state === "UPCOMING" || r.state === "SOON") && r.show_date !== r.due_date ? ` · shown from ${r.show_date}` : ""}
          {r.scope === "ORGANIZATION" && r.owner ? ` · set by ${r.owner}` : ""}
          {r.link ? <> · <Link to={r.link.url}>{r.link.label}</Link></> : null}
          {r.repeat_label ? <> · <span data-testid="reminder-repeat">{r.repeat_label}</span></> : null}
        </div>
        {/* 2.7.0 (#626): the link of a repeating reminder follows into its due date's Fiscal Year */}
        {r.link_notice ? (
          <div className={r.link_notice.level === "warning" ? "warn-text" : "muted"} data-testid="reminder-link-notice"
               role={r.link_notice.level === "warning" ? "alert" : undefined}>
            {r.link_notice.level === "warning" ? "⚠ " : ""}{r.link_notice.text}
          </div>
        ) : null}
        {r.details && !shut ? <div className="pre-wrap"><Linkify text={r.details} /></div> : null}
        {/* 2.7.0 (#625): the Links list - opens in a new tab, the address shown on hover */}
        {r.web_links?.length && !shut ? (
          <div className="reminder-web-links" data-testid="reminder-web-links">
            Links:{" "}
            {r.web_links.map((l: any, i: number) => (
              <span key={i}>{i ? " · " : ""}<ExternalLink href={l.url} title={l.url}>{l.label}</ExternalLink> <span className="muted">↗</span></span>
            ))}
          </div>
        ) : null}
        <TaskList r={r} onChanged={onChanged} collapsed={shut} />{/* 2.4.0 (#551) */}
        {r.state === "RESOLVED" ? <div className="muted">Resolved {String(r.resolved_at).slice(0, 10)} by {r.resolved_by || "?"}{r.resolution_note ? <> — <Linkify text={r.resolution_note} /></> : ""}</div> : null}
        {/* 2.7.0 (#628): what was done - opens in a new tab; removing marks it removed (kept, audited) */}
        {r.attachments?.length ? (
          <div className="reminder-attachments" data-testid="reminder-attachments">
            📎{" "}
            {r.attachments.map((a: any, i: number) => (
              <span key={a.id}>{i ? " · " : ""}<a href={a.content_url} target="_blank" rel="noopener">{a.original_filename}</a>
                {a.can_remove && onChanged && !paused ? <> <button type="button" className="small link-button" aria-label={`Remove ${a.original_filename}`}
                  onClick={async () => { if (window.confirm(`Remove “${a.original_filename}” from this reminder? It's kept in the history.`)) { await api.post(`/api/reminders/${r.id}/attachments/${a.id}/remove`); onChanged(); } }}>×</button></> : null}
              </span>
            ))}
          </div>
        ) : null}
        {/* 2.5.0 (#594): what resolved it - a link that opens it (label only without access) */}
        {r.state === "RESOLVED" && (r.resolution_link || r.can_edit_resolution_link) ? (
          <div data-testid="reminder-resolution-link">
            {r.resolution_link ? <>Resolved by: {r.resolution_link.url ? <Link to={r.resolution_link.url}>{r.resolution_link.label}</Link> : <span>{r.resolution_link.label}</span>}</> : null}
            {r.can_edit_resolution_link && onChanged && !paused ? <ResolutionLinkEditor r={r} onChanged={onChanged} /> : null}
          </div>
        ) : null}
      </div>
      <div className="row-actions">
        {/* #215: Edit stays visible, the other actions are in the ⋯ menu */}
        {r.can_edit && onEdit ? <button className="small" aria-label={`Edit ${r.title}`} onClick={() => onEdit(r)}>Edit</button> : null}
        <RowMenu name={r.title} actions={[
          r.can_resolve && onResolve && { label: "Resolve…", onClick: () => onResolve(r) },
          r.can_reopen && onReopen && { label: "Reopen", onClick: () => onReopen(r) },
          // 2.4.0 (#551): a shown reminder's tasks stay editable (the full Edit covers them before that)
          r.can_edit_tasks && !r.can_edit && onEditTasks && { label: r.steps ? "Edit steps…" : "Add steps…", onClick: () => onEditTasks(r) },
          // 2.7.0 (#627): Details, the link and web links while Due and after resolving
          r.can_edit_details && onEditDetails && { label: "Edit details and links…", onClick: () => onEditDetails(r) },
          r.can_attach && onAttach && { label: "Add attachment…", onClick: () => onAttach(r) },   // 2.7.0 (#628)
          r.can_edit && onDelete && { label: "Delete", onClick: () => onDelete(r), danger: true },
        ]} />
      </div>
    </li>
  );
}

export default function Notifications() {
  const { can, me } = useMe();
  // 2.7.0 (#641): Due · Upcoming (near-term, only with a window set on My account) · Scheduled (for those who manage
  // reminders: Budget Managers, and owners of personal ones) · Resolved
  const tabs: View[] = ["due", ...((me.reminder_soon_months || 0) > 0 ? ["soon" as View] : []),
    ...(can("reminder.personal") || can("reminder.org_manage") ? ["upcoming" as View] : []), "resolved"];
  // 2.7.0 (#627): /notifications?view=upcoming opens a tab (the "not copied" warning links to the next occurrence)
  const [view, setView] = useState<View>(() => {
    const q = new URLSearchParams(window.location.search).get("view") as View | null;
    return q && tabs.includes(q) ? q : "due";
  });
  const [editDetails, setEditDetails] = useState<any>(null);
  const [attaching, setAttaching] = useState<any>(null);   // 2.7.0 (#628)
  const [items, setItems] = useState<any[] | null>(null);
  const [err, setErr] = useState<unknown>(null);
  const [edit, setEdit] = useState<any>(null);
  const [resolving, setResolving] = useState<any>(null);
  const [editTasks, setEditTasks] = useState<any>(null);   // 2.4.0 (#551)
  const canCreate = can("reminder.personal") || can("reminder.org_manage");
  // 2.7.0 (#644): the Resolved tab opens at the last 3 months; the choice isn't remembered
  const [range, setRange] = useState("3m");
  // 2.7.0 (#643): Budget Managers' Due and Resolved show their own by default; the others are one choice away
  const [who, setWho] = useState("mine");
  const whoFilter = can("reminder.org_manage") && (view === "due" || view === "resolved");
  const [ranges, setRanges] = useState<{ key: string; label: string; from: string | null; to: string | null }[]>([]);
  useEffect(() => { if (view === "resolved" && !ranges.length) api.get("/api/reminders/resolved-ranges").then(setRanges, () => undefined); }, [view]); // eslint-disable-line react-hooks/exhaustive-deps
  // 2.7.0: only the answer to the latest choice is shown - switching tab or filter quickly could otherwise let an
  // earlier, slower answer replace the list
  const latest = useRef(0);
  const load = () => {
    const n = ++latest.current;
    return api.get(`/api/reminders?view=${view}${view === "resolved" ? `&range=${range}` : ""}${whoFilter ? `&who=${who}` : ""}`)
      .then((x) => { if (n === latest.current) setItems(x); }, (x) => { if (n === latest.current) setErr(x); });
  };
  useEffect(() => { setItems(null); load(); }, [view, range, who]); // eslint-disable-line react-hooks/exhaustive-deps
  const changed = () => { load(); window.dispatchEvent(new Event(REMINDERS_CHANGED)); };
  const act = async (fn: () => Promise<any>) => {
    setErr(null);
    try { await fn(); changed(); } catch (x) { setErr(x); }
  };
  const empty: Record<View, string> = { due: "Nothing needs your attention.",
    soon: `Nothing is coming up in the next ${me.reminder_soon_months} month${me.reminder_soon_months === 1 ? "" : "s"}.`,
    upcoming: "No scheduled reminders.", resolved: "No resolved reminders." };
  const label: Record<View, string> = { due: "Due", soon: "Upcoming", upcoming: "Scheduled", resolved: "Resolved" };
  return (
    <div>
      <div className="page-head">
        <h1>Notifications</h1>
        {canCreate ? <button className="primary" onClick={() => setEdit({})}>New reminder</button> : null}
      </div>
      <div role="tablist" className="row">
        {tabs.map((v) => (
          <button key={v} role="tab" aria-selected={view === v} className={view === v ? "primary" : ""} onClick={() => setView(v)}>
            {label[v]}
          </button>
        ))}
      </div>
      {whoFilter ? (
        <Field label="Show">
          <select aria-label="Show" value={who} onChange={(e) => setWho(e.target.value)}>
            <option value="mine">Mine (Everyone and Budget Managers)</option>
            <option value="others">Assigned to others</option>
            <option value="all">All</option>
          </select>
        </Field>
      ) : null}
      {view === "resolved" && ranges.length ? (
        <Field label="Resolved in">
          <select aria-label="Resolved in" value={range} onChange={(e) => setRange(e.target.value)}>
            {ranges.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}
          </select>
        </Field>
      ) : null}
      <ErrorBox error={err} />
      {!items ? <Loading /> : !items.length ? <p className="muted">{view === "resolved" && range !== "all"
        ? (() => { const x = ranges.find((y) => y.key === range); return x ? `No reminders resolved from ${x.from} to ${x.to}.` : empty[view]; })()
        : empty[view]}</p> : (
        <ul className="reminders">
          {items.map((r) => (
            <ReminderItem key={r.id} r={r} onResolve={setResolving} onEdit={setEdit} onEditTasks={setEditTasks} onEditDetails={setEditDetails}
              onAttach={setAttaching} onChanged={changed}
              onReopen={(x) => act(() => api.post(`/api/reminders/${x.id}/reopen`))}
              onDelete={(x) => window.confirm(`Delete the reminder “${x.title}”?`) && act(() => api.delete(`/api/reminders/${x.id}`))} />
          ))}
        </ul>
      )}
      {edit ? <ReminderForm current={edit} onClose={() => setEdit(null)} onSaved={() => { setEdit(null); changed(); }} /> : null}
      {resolving ? <ResolveDialog r={resolving} onClose={() => setResolving(null)} onDone={() => { setResolving(null); changed(); }} /> : null}
      {editTasks ? <TasksDialog r={editTasks} onClose={() => setEditTasks(null)} onSaved={() => { setEditTasks(null); changed(); }} /> : null}
      {editDetails ? <DetailsDialog r={editDetails} onClose={() => setEditDetails(null)} onSaved={() => { setEditDetails(null); changed(); }} /> : null}
      {attaching ? <AttachDialog r={attaching} onClose={() => setAttaching(null)} onSaved={() => { setAttaching(null); changed(); }} /> : null}
    </div>
  );
}

export function ResolveDialog({ r, onClose, onDone }: { r: any; onClose: () => void; onDone: () => void }) {
  const [note, setNote] = useState("");
  const [stop, setStop] = useState(false);
  const [link, setLink] = useState<any>(null);       // 2.5.0 (#594): { type, id, label } or null
  const [files, setFiles] = useState<File[]>([]);    // 2.7.0 (#628): uploaded once it's resolved
  const [resolved, setResolved] = useState(false);
  const { upload, dialog } = useAttachmentUpload();
  const [err, setErr] = useState<unknown>(null);
  const open: any[] = (r.tasks || []).filter((t: any) => !t.done && !t.objective);   // 2.4.0 (#551): steps kept as skipped; a note is required
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {
      if (!resolved) {
        await api.post(`/api/reminders/${r.id}/resolve`, { note: note || null, stop_repeating: stop,
          resolution_link_type: link?.type ?? null, resolution_link_id: link?.id ?? null });
        setResolved(true);
      }
    } catch (x) { setErr(x); return; }
    // the reminder is resolved; a file that can't be attached is reported and can be added later (⋯ → Add attachment…)
    const left: File[] = [];
    for (const f of files) {
      try { await upload(`/api/reminders/${r.id}/attachments`, f); } catch (x) { left.push(f); setErr(x); }
    }
    if (left.length) { setFiles(left); return; }
    onDone();
  };
  return (
    <Modal title="Resolve reminder" onClose={onClose}>
      <GuardedForm onSubmit={submit}>
        <p><b>{r.title}</b> — due {r.due_date}</p>
        <ErrorBox error={err} />
        {open.length && !resolved ? (
          <div className="alert warn" role="note">
            {open.length} step{open.length === 1 ? " isn't" : "s aren't"} completed and will be shown as skipped: {open.map((t) => t.title).join(", ")}. Say why in the note.
          </div>
        ) : null}
        {!resolved ? <Field label={open.length ? "Note" : "Note (optional)"} hint="Kept with the reminder and in the audit log."><input required={open.length > 0} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} /></Field> : null}
        {resolved ? <div className="alert info" role="status">Resolved. The files below weren't attached: try again, or add them later with ⋯ → Add attachment….</div> : null}
        {!resolved ? <LinkPicker value={link} onChange={setLink} /> : null}
        <Field label="Attachments (optional)" hint="What was done: the filed form, a confirmation, a receipt. PDF, JPG or PNG, 5 MB each. Kept with the reminder only (not in reports).">
          <input type="file" multiple accept=".pdf,.jpg,.jpeg,.png" data-testid="resolve-attachments"
                 onChange={(e) => setFiles(Array.from(e.target.files || []))} />
        </Field>
        {files.length ? <p className="hint">{files.map((f) => f.name).join(", ")}</p> : null}
        {r.repeat_label && !resolved ? (
          r.next_due ? (
            <>
              <p className="hint">{r.repeat_label}. {stop ? "No further reminder will be created." : `The next one will be due ${r.next_due}.`}</p>
              <label className="check"><input type="checkbox" checked={stop} onChange={(e) => setStop(e.target.checked)} /> Stop repeating after this one</label>
            </>
          ) : <p className="hint">{r.repeat_label}. This is the last one.</p>
        ) : null}
        <div className="actions">
          <button type="button" onClick={resolved ? onDone : onClose}>{resolved ? "Close" : "Cancel"}</button>
          <button className="primary" type="submit">{resolved ? "Attach" : "Mark as resolved"}</button>
        </div>
      </GuardedForm>
      {dialog}
    </Modal>
  );
}

/** 2.7.0 (#628): add attachments to a resolved reminder later. */
export function AttachDialog({ r, onClose, onSaved }: { r: any; onClose: () => void; onSaved: () => void }) {
  const [files, setFiles] = useState<File[]>([]);
  const [err, setErr] = useState<unknown>(null);
  const { upload, dialog } = useAttachmentUpload();
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {
      for (const f of files) await upload(`/api/reminders/${r.id}/attachments`, f);
      onSaved();
    } catch (x) { setErr(x); }
  };
  return (
    <Modal title="Add attachment" onClose={onClose}>
      <GuardedForm onSubmit={submit}>
        <p><b>{r.title}</b> — resolved {String(r.resolved_at).slice(0, 10)}</p>
        <ErrorBox error={err} />
        <Field label="Files" hint="PDF, JPG or PNG, 5 MB each. Kept with the reminder only (not in reports).">
          <input type="file" multiple required accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setFiles(Array.from(e.target.files || []))} />
        </Field>
        <div className="actions"><button type="button" onClick={onClose}>Cancel</button><button className="primary" type="submit">Attach</button></div>
      </GuardedForm>
      {dialog}
    </Modal>
  );
}

// 2.7.0 (#625, BR-REM-LINK-002): the Links list - label + web address, https:// or http:// only, up to 10
type WebLink = { label: string; url: string };
const WEB_URL = /^https?:\/\/[^\s/?#]+\S*$/i;

export function WebLinksEditor({ value, onChange }: { value: WebLink[]; onChange: (v: WebLink[]) => void }) {
  const put = (i: number, k: keyof WebLink, x: string) => onChange(value.map((l, j) => (j === i ? { ...l, [k]: x } : l)));
  return (
    <fieldset className="web-links-editor" data-testid="web-links-editor">
      <legend>Links (optional)</legend>
      <p className="hint">Web pages for this reminder, e.g. a filing portal. They open in a new tab. Web addresses typed in
        the details or a step are links too.</p>
      {value.map((l, i) => (
        <div className="row fields" key={i}>
          <Field label={`Label ${i + 1}`}><input required maxLength={80} value={l.label} onChange={(e) => put(i, "label", e.target.value)} /></Field>
          <Field label={`Web address ${i + 1}`} hint="https://…">
            <input type="url" required maxLength={2000} pattern="[Hh][Tt][Tt][Pp][Ss]?://.+" value={l.url}
                   title="A web address starting with https:// or http://" onChange={(e) => put(i, "url", e.target.value)}
                   aria-invalid={l.url !== "" && !WEB_URL.test(l.url)} />
          </Field>
          <button type="button" className="small" aria-label={`Remove link ${i + 1}`} onClick={() => onChange(value.filter((_, j) => j !== i))}>Remove</button>
        </div>
      ))}
      {value.length < 10 ? <button type="button" className="small" onClick={() => onChange([...value, { label: "", url: "" }])}>Add link</button> : null}
    </fieldset>
  );
}

const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];   // 2.7.0 (#642)

function ReminderForm({ current, onClose, onSaved }: { current: any; onClose: () => void; onSaved: () => void }) {
  const { can } = useMe();
  const org = can("reminder.org_manage");
  const personal = can("reminder.personal");
  const [v, setV] = useState({
    scope: current.scope || (personal ? "PERSONAL" : "ORGANIZATION"), title: current.title || "", details: current.details || "",
    due_date: current.due_date || todayIso(), notify_days_before: String(current.notify_days_before ?? 0),
    link_type: current.link_type || "", link_id: current.link_id ? String(current.link_id) : "",
    repeat: current.repeat_every ? "yes" : "no", repeat_every: String(current.repeat_every ?? 1),
    repeat_unit: ["DAY", "WEEK", "MONTH", "YEAR"].includes(current.repeat_unit) ? current.repeat_unit : "MONTH",
    // 2.7.0 (#642): the pattern; INTERVAL = every N days/weeks/months/years (repeat_unit)
    pattern: ["NTH_WEEKDAY", "WEEKDAYS", "MONTH_END"].includes(current.repeat_unit) ? current.repeat_unit : "INTERVAL",
    repeat_nth: String(current.repeat_nth ?? 1), nth_day: String((current.repeat_weekdays || [4])[0]),
    ends: current.repeat_count ? "count" : current.repeat_until ? "until" : "never",
    repeat_until: current.repeat_until || "", repeat_count: String(current.repeat_count ?? 12),
    weekdays_only: !!current.repeat_weekdays_only,
    assigned_role: current.assigned_role || "",   // 2.7.0 (#643): "" = Everyone
  });
  const [days, setDays] = useState<number[]>(current.repeat_unit === "WEEKDAYS" ? current.repeat_weekdays || [] : []);   // #642
  const [tasks, setTasks] = useState<TaskDraft[]>(draftsOf(current.tasks));   // 2.4.0 (#551)
  const [links, setLinks] = useState<WebLink[]>((current.web_links || []).map((l: WebLink) => ({ ...l })));   // 2.7.0 (#625)
  const [err, setErr] = useState<unknown>(null);
  const opts = useLinkOptions(v.link_type, setErr);
  const set = (k: string) => (e: any) => setV({ ...v, [k]: e.target.value });
  const repeats = v.scope === "ORGANIZATION" && v.repeat === "yes";
  const many = Number(v.repeat_every || 1) !== 1;
  const patterned = repeats && v.pattern !== "INTERVAL";     // 2.7.0 (#642)
  const toggleDay = (d: number) => setDays(days.includes(d) ? days.filter((x) => x !== d) : [...days, d].sort());
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    const body = { scope: v.scope, title: v.title, details: v.details || null, due_date: v.due_date,
                   notify_days_before: Number(v.notify_days_before || 0),
                   link_type: v.link_type || null, link_id: v.link_type && v.link_id ? Number(v.link_id) : null,
                   repeat_every: repeats ? Number(v.repeat_every || 1) : null,
                   repeat_unit: repeats ? (v.pattern === "INTERVAL" ? v.repeat_unit : v.pattern) : null,
                   repeat_until: repeats && v.ends === "until" && v.repeat_until ? v.repeat_until : null,
                   // 2.7.0 (#642)
                   repeat_nth: repeats && v.pattern === "NTH_WEEKDAY" ? Number(v.repeat_nth) : null,
                   repeat_weekdays: !repeats ? null : v.pattern === "NTH_WEEKDAY" ? [Number(v.nth_day)] : v.pattern === "WEEKDAYS" ? days : null,
                   repeat_count: repeats && v.ends === "count" ? Number(v.repeat_count || 1) : null,
                   repeat_weekdays_only: repeats && v.weekdays_only,
                   ...tasksBody(tasks),
                   assigned_role: v.scope === "ORGANIZATION" && v.assigned_role ? v.assigned_role : null,
                   web_links: links.filter((l) => l.label.trim() || l.url.trim()) };
    try {
      if (current.id) await api.put(`/api/reminders/${current.id}`, body); else await api.post("/api/reminders", body);
      onSaved();
    } catch (x) { setErr(x); }
  };
  return (
    <Modal title={current.id ? "Edit reminder" : "New reminder"} onClose={onClose} wide>
      <GuardedForm onSubmit={submit}>
        <ErrorBox error={err} />
        {!current.id && org && personal ? (
          <Field label="For" hint="Organization reminders are shown to every financial user and to Auditors.">
            <select value={v.scope} onChange={set("scope")}><option value="PERSONAL">Just me (personal)</option><option value="ORGANIZATION">The whole organization</option></select>
          </Field>
        ) : <p className="muted">{v.scope === "ORGANIZATION" ? "Organization reminder" : "Personal reminder (only you see it)"}</p>}
        <Field label="Reminder"><input required maxLength={200} value={v.title} onChange={set("title")} /></Field>
        <Field label="Details (optional)"><textarea rows={2} maxLength={2000} value={v.details} onChange={set("details")} /></Field>
        <div className="row fields">
          <Field label={patterned ? "Starts on" : "Due date"} hint={patterned ? "The first one is the first matching date on or after this date." : undefined}>
            <input type="date" required value={v.due_date} onChange={set("due_date")} /></Field>
          <Field label="Show days before" hint="0 = on the due date."><input type="number" min={0} max={365} value={v.notify_days_before} onChange={set("notify_days_before")} /></Field>
        </div>
        {v.scope === "ORGANIZATION" ? (
          <Field label="Who it's for" hint="Assigned to one role, it's Due (and in the bell) only for that role, and that role resolves it. Budget Managers can still find it under Assigned to others.">
            <select value={v.assigned_role} onChange={set("assigned_role")}>
              <option value="">Everyone</option><option value="BUDGET_MANAGER">Budget Managers</option>
              <option value="REGISTER_USER">Register Users</option><option value="BUDGET_USER">Budget Users</option>
              <option value="AUDITOR">Auditors</option>
            </select>
          </Field>
        ) : null}
        {v.scope === "ORGANIZATION" ? (
          <>
          <div className="row fields">
            <Field label="Repeat">
              <select value={v.repeat} onChange={set("repeat")}><option value="no">Does not repeat</option><option value="yes">Repeats</option></select>
            </Field>
            {repeats ? (
              <Field label="Pattern">
                <select value={v.pattern} onChange={set("pattern")}>
                  <option value="INTERVAL">Every N days, weeks, months or years</option>
                  <option value="NTH_WEEKDAY">On a weekday of the month (e.g. the fourth Friday)</option>
                  <option value="WEEKDAYS">On certain days of the week</option>
                  <option value="MONTH_END">On the last day of the month</option>
                </select>
              </Field>
            ) : null}
          </div>
          {repeats ? (
            <div className="row fields" data-testid="repeat-pattern">
              {v.pattern === "NTH_WEEKDAY" ? (
                <>
                  <Field label="Week">
                    <select value={v.repeat_nth} onChange={set("repeat_nth")}>
                      {[["1", "First"], ["2", "Second"], ["3", "Third"], ["4", "Fourth"], ["-1", "Last"]].map(([k, l]) => <option key={k} value={k}>{l}</option>)}
                    </select>
                  </Field>
                  <Field label="Day">
                    <select value={v.nth_day} onChange={set("nth_day")}>{DAY_NAMES.map((n, i) => <option key={i} value={String(i)}>{n}</option>)}</select>
                  </Field>
                </>
              ) : null}
              {v.pattern === "WEEKDAYS" ? (
                <fieldset className="choices" aria-label="Days of the week">
                  <legend className="sr-only">Days of the week</legend>
                  <div className="row">{DAY_NAMES.map((n, i) => (
                    <label key={i} className="check"><input type="checkbox" checked={days.includes(i)} disabled={v.weekdays_only && i >= 5}
                      onChange={() => toggleDay(i)} /> {n.slice(0, 3)}</label>))}</div>
                </fieldset>
              ) : null}
              <Field label="Every" hint={v.pattern === "INTERVAL" ? undefined : v.pattern === "WEEKDAYS" ? (many ? "weeks" : "week") : (many ? "months" : "month")}>
                <input type="number" required min={1} max={v.pattern === "INTERVAL" ? 365 : 120} value={v.repeat_every} onChange={set("repeat_every")} /></Field>
              {v.pattern === "INTERVAL" ? (
                <Field label="Period">
                  <select value={v.repeat_unit} onChange={set("repeat_unit")}>
                    <option value="DAY">{many ? "days" : "day"}</option><option value="WEEK">{many ? "weeks" : "week"}</option>
                    <option value="MONTH">{many ? "months" : "month"}</option><option value="YEAR">{many ? "years" : "year"}</option>
                  </select>
                </Field>
              ) : null}
            </div>
          ) : null}
          {repeats ? (
            <div className="row fields">
              <Field label="Ends">
                <select value={v.ends} onChange={set("ends")}>
                  <option value="never">Never</option><option value="until">On a date</option><option value="count">After a number of times</option>
                </select>
              </Field>
              {v.ends === "until" ? <Field label="Until"><input type="date" required min={v.due_date} value={v.repeat_until} onChange={set("repeat_until")} /></Field> : null}
              {v.ends === "count" ? <Field label="Times" hint="Including the first one."><input type="number" required min={1} max={999} value={v.repeat_count} onChange={set("repeat_count")} /></Field> : null}
            </div>
          ) : null}
          {repeats ? (
            <label className="check"><input type="checkbox" checked={v.weekdays_only}
              onChange={(e) => { setV({ ...v, weekdays_only: e.target.checked }); if (e.target.checked) setDays(days.filter((d) => d < 5)); }} />
              {" "}Weekdays only — one that falls on a Saturday or Sunday is due the Friday before</label>
          ) : null}
          </>
        ) : null}
        {repeats ? <p className="hint">Each time it is resolved, the next one is created, counted from the first date of the series (not from the day it was
          resolved). With weekdays only, a moved one is shown the same number of days before its new date, and the next one is back on the pattern.</p> : null}
        <LinkToFields linkType={v.link_type} linkId={v.link_id} opts={opts}
          onType={(t) => setV({ ...v, link_type: t, link_id: "" })} onId={(id) => setV({ ...v, link_id: id })} />
        <WebLinksEditor value={links} onChange={setLinks} />
        <TaskEditor title={v.title} value={tasks} onChange={setTasks} />
        <p className="hint">Once it is shown, a reminder stays in everyone's notifications until it is resolved. Its title, dates and repeat can be changed only before that; its details, links and tasks can still be changed.</p>
        <div className="actions"><button type="button" onClick={onClose}>Cancel</button><button className="primary" type="submit">Save</button></div>
      </GuardedForm>
    </Modal>
  );
}

/** The options of "Link to" for the chosen kind (a Fiscal Year, a budget of any year, a bank account). */
function useLinkOptions(linkType: string, setErr: (x: unknown) => void) {
  const [opts, setOpts] = useState<{ value: string; label: string }[]>([]);
  useEffect(() => {
    setOpts([]);
    const v = { link_type: linkType };
    if (v.link_type === "FISCAL_YEAR") api.get("/api/fiscal-years").then((y) => setOpts(y.map((f: any) => ({ value: String(f.id), label: f.label }))), setErr);
    else if (v.link_type === "BANK_ACCOUNT") api.get("/api/bank-accounts").then((a) => setOpts(a.map((x: any) => ({ value: String(x.id), label: x.label }))), setErr);
    else if (v.link_type === "BUDGET") {
      api.get("/api/fiscal-years").then(async (ys) => {
        const out: { value: string; label: string }[] = [];
        for (const y of ys) {
          const t = await api.get(`/api/budgets?fiscal_year_id=${y.id}`);
          for (const p of [...t.income, ...t.expense]) {
            out.push({ value: String(p.id), label: `${y.display_name} · ${p.label}` });
            for (const c of p.children || []) out.push({ value: String(c.id), label: `${y.display_name} · ${c.label}` });
          }
        }
        setOpts(out);
      }, setErr);
    }
  }, [linkType]);
  return opts;
}

function LinkToFields({ linkType, linkId, opts, onType, onId }: {
  linkType: string; linkId: string; opts: { value: string; label: string }[]; onType: (t: string) => void; onId: (id: string) => void;
}) {
  return (
    <div className="row fields">
      <Field label="Link to (optional)">
        <select value={linkType} onChange={(e) => onType(e.target.value)}>
          <option value="">— nothing —</option><option value="FISCAL_YEAR">A Fiscal Year</option><option value="BUDGET">A budget</option><option value="BANK_ACCOUNT">A bank account</option>
        </select>
      </Field>
      {linkType ? (
        <Field label="Item">
          <select required value={linkId} onChange={(e) => onId(e.target.value)}>
            <option value="">— choose —</option>
            {opts.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </Field>
      ) : null}
    </div>
  );
}

/** 2.7.0 (#627, BR-REM-EDIT-001): Details, the item link and web links of a Due or resolved reminder. The title, dates,
 * show-days-before, scope and repeat stay as they are once a reminder is shown. */
export function DetailsDialog({ r, onClose, onSaved }: { r: any; onClose: () => void; onSaved: () => void }) {
  const [details, setDetails] = useState<string>(r.details || "");
  const [linkType, setLinkType] = useState<string>(r.link_type || "");
  const [linkId, setLinkId] = useState<string>(r.link_id ? String(r.link_id) : "");
  const [links, setLinks] = useState<WebLink[]>((r.web_links || []).map((l: WebLink) => ({ ...l })));
  const [err, setErr] = useState<unknown>(null);
  const opts = useLinkOptions(linkType, setErr);
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {
      await api.put(`/api/reminders/${r.id}/details`, { details: details || null, link_type: linkType || null,
        link_id: linkType && linkId ? Number(linkId) : null, web_links: links.filter((l) => l.label.trim() || l.url.trim()) });
      onSaved();
    } catch (x) { setErr(x); }
  };
  return (
    <Modal title="Edit details and links" onClose={onClose} wide>
      <GuardedForm onSubmit={submit}>
        <ErrorBox error={err} />
        <p><b>{r.title}</b> — due {r.due_date}{r.repeat_label ? ` · ${r.repeat_label}` : ""}</p>
        <p className="hint">{r.state === "RESOLVED" ? "This reminder is resolved" : "This reminder is shown"}, so its title, due date,
          show-days-before and repeat can't be changed{r.state === "RESOLVED" ? "" : " (resolve it instead)"}. Its details and links can.</p>
        {r.next_occurrence ? (
          <div className="alert warn" role="alert" data-testid="details-not-copied">
            The next one (due {r.next_occurrence.due_date}) already exists: this change isn't copied to it.{" "}
            <Link to="/notifications?view=upcoming">Update it under Scheduled</Link> (or Upcoming, if it's coming up soon) if it needs the same change.
          </div>
        ) : null}
        <Field label="Details (optional)"><textarea rows={3} maxLength={2000} value={details} onChange={(e) => setDetails(e.target.value)} /></Field>
        <LinkToFields linkType={linkType} linkId={linkId} opts={opts}
          onType={(t) => { setLinkType(t); setLinkId(""); }} onId={setLinkId} />
        <WebLinksEditor value={links} onChange={setLinks} />
        <div className="actions"><button type="button" onClick={onClose}>Cancel</button><button className="primary" type="submit">Save</button></div>
      </GuardedForm>
    </Modal>
  );
}

/** Dashboard section: due reminders (rendered only when there are any). */
export function DashboardNotifications() {
  const [items, setItems] = useState<any[]>([]);
  const [resolving, setResolving] = useState<any>(null);
  const [editTasks, setEditTasks] = useState<any>(null);       // 2.7.0 (#627): the same ⋯ actions as All reminders
  const [editDetails, setEditDetails] = useState<any>(null);
  const load = () => api.get("/api/reminders?view=due").then(setItems, () => undefined);
  useEffect(() => { load(); }, []);
  const changed = () => { load(); window.dispatchEvent(new Event(REMINDERS_CHANGED)); };
  if (!items.length) return null;
  return (
    <section className="card" aria-labelledby="dash-notif-h">
      <div className="charts-head"><h2 id="dash-notif-h">Notifications ({items.length})</h2><Link to="/notifications">All reminders</Link></div>
      <ul className="reminders">{items.map((r) => <ReminderItem key={r.id} r={r} onResolve={setResolving} collapsible
        onEditTasks={setEditTasks} onEditDetails={setEditDetails} onChanged={changed} />)}</ul>
      {resolving ? <ResolveDialog r={resolving} onClose={() => setResolving(null)} onDone={() => { setResolving(null); changed(); }} /> : null}
      {editTasks ? <TasksDialog r={editTasks} onClose={() => setEditTasks(null)} onSaved={() => { setEditTasks(null); changed(); }} /> : null}
      {editDetails ? <DetailsDialog r={editDetails} onClose={() => setEditDetails(null)} onSaved={() => { setEditDetails(null); changed(); }} /> : null}
    </section>
  );
}

/** 2.5.0 (#594): "What resolved it (optional)": a register transaction or an event, searched by number, entity,
 * description or amount / by name. */
export function LinkPicker({ value, onChange }: { value: any; onChange: (v: any) => void }) {
  const { me, can } = useMe();
  const kinds = [can("register.view") && { id: "TRANSACTION", label: "Transaction" },
                 me.modules?.fundraisers && can("fundraiser.view") && { id: "EVENT", label: "Event" }].filter(Boolean) as { id: string; label: string }[];
  const [kind, setKind] = useState(value?.type || "");
  const [q, setQ] = useState("");
  const [opts, setOpts] = useState<any[]>([]);
  useEffect(() => {
    if (!kind) { setOpts([]); return; }
    const t = setTimeout(() => api.get(`/api/reminders/resolution-link-options?kind=${kind}&q=${encodeURIComponent(q.trim())}`).then(setOpts, () => setOpts([])), 250);
    return () => clearTimeout(t);
  }, [kind, q]);
  if (!kinds.length) return null;
  return (
    <fieldset className="resolution-link-picker" data-testid="resolution-link-picker">
      <legend>What resolved it (optional)</legend>
      {value ? <p>Linked: <b>{value.label}</b> <button type="button" className="small" onClick={() => onChange(null)}>Remove</button></p> : null}
      <div className="row fields">
        <Field label="Kind">
          <select value={kind} onChange={(e) => { setKind(e.target.value); setQ(""); }}>
            <option value="">— none —</option>
            {kinds.map((k) => <option key={k.id} value={k.id}>{k.label}</option>)}
          </select>
        </Field>
        {kind ? <Field label="Search"><input value={q} onChange={(e) => setQ(e.target.value)} placeholder={kind === "TRANSACTION" ? "Number, entity, description or amount" : "Event name"} /></Field> : null}
      </div>
      {kind && opts.length ? (
        <ul className="plain resolution-link-options">{opts.map((o) => (
          <li key={`${o.type}-${o.id}`}><button type="button" className="small" onClick={() => onChange(o)}>Use</button> {o.label}</li>
        ))}</ul>
      ) : kind ? <p className="muted">Nothing found.</p> : null}
    </fieldset>
  );
}

/** 2.5.0 (#594): add, change or remove what resolved a resolved reminder (audited). */
function ResolutionLinkEditor({ r, onChanged }: { r: any; onChanged: () => void }) {
  const [open, setOpen] = useState(false);
  const [link, setLink] = useState<any>(r.resolution_link);
  const [err, setErr] = useState<unknown>(null);
  const save = async () => {
    setErr(null);
    try {
      await api.put(`/api/reminders/${r.id}/resolution-link`, { resolution_link_type: link?.type ?? null, resolution_link_id: link?.id ?? null });
      setOpen(false); onChanged();
    } catch (x) { setErr(x); }
  };
  return (
    <>
      {" "}<button type="button" className="small" onClick={() => setOpen(true)}>{r.resolution_link ? "Change link…" : "Link what resolved it…"}</button>
      {open ? (
        <Modal title="What resolved it" onClose={() => setOpen(false)}>
          <p><b>{r.title}</b></p>
          <ErrorBox error={err} />
          <LinkPicker value={link} onChange={setLink} />
          <div className="actions"><button type="button" onClick={() => setOpen(false)}>Cancel</button><button className="primary" onClick={save}>Save</button></div>
        </Modal>
      ) : null}
    </>
  );
}
