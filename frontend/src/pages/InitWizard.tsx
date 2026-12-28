/** The first start (2.7.0, #683: in stages, one topic per screen, so each choice gets read). Nothing is saved until
 *  Initialize on the Review stage: one request sets up the organization, the Administrator and every choice. Two-step
 *  verification (servers) and the security questions follow, as before. */
import { lazy, Suspense, useEffect, useState, type FormEvent, type ReactNode } from "react";
import { api, preAuthCsrf } from "../api";
import { ErrorBox, Field, GuardedForm } from "../components";
import { RestorePanel } from "./BackupRestore";
import { PasswordChecklist } from "../PasswordChecklist";
import { REQUIRED_DEFAULTS, RequiredDocsChecks, type RequiredDocs } from "../requiredDocs";

const SetupGuide = lazy(() => import("./SetupGuide"));

const STAGES = ["Welcome", "Administrator", "Organization", "Required documentation", "Optional modules", "Backups", "Review"] as const;
/** The user guide page each stage's Help opens (docs/guide). */
const HELP: Record<number, [string, string]> = {
  1: ["getting-started", "who-does-what"], 2: ["system-about", "organization-logos"], 3: ["system-about", "required-documentation"],
  4: ["system-about", "optional-modules"], 5: ["backup-and-restore", "backups"], 6: ["getting-started", "first-start"], 0: ["getting-started", "first-start"],
};
const MODULES: [keyof Modules, string, string][] = [
  ["fundraisers", "Events & Fundraisers", "Track events of every kind (fundraisers, a picnic, a members' dinner) with their income, expenses and net."],
  ["checks", "Payments", "Print checks on check stock, with cover letters and envelopes."],
  ["donations", "Donations", "Donation receipt letters and year-end statements for donors."],
  ["invoices", "Invoices", "Bill members and customers, and record their payments into the right budget."],
];
type Modules = { fundraisers: boolean; checks: boolean; donations: boolean; invoices: boolean };
const ORG_FIELDS = ["address_line1", "address_line2", "city", "state_region", "postal_code", "country", "phone", "email", "ein"] as const;
/** Which stage a field the server refused belongs to, to go back to it. */
const FIELD_STAGE = (field: string | undefined): number =>
  !field ? 6 : field.startsWith("admin_") || field.startsWith("password") ? 1 : field === "workspace_name" || field === "logo" || (ORG_FIELDS as readonly string[]).includes(field) ? 2
    : field === "confirm_text" ? 3 : 6;

export default function InitWizard({ onDone }: { onDone: () => void }) {
  const [stage, setStage] = useState(0);
  const [a, setA] = useState({ admin_first_name: "", admin_last_name: "", admin_username: "", admin_email: "", password: "", password_confirmation: "" });
  const [org, setOrg] = useState<Record<string, string>>({ workspace_name: "", ...Object.fromEntries(ORG_FIELDS.map((k) => [k, ""])) });
  const [logo, setLogo] = useState<{ name: string; b64: string; url: string } | null>(null);
  const [req, setReq] = useState<RequiredDocs>(REQUIRED_DEFAULTS);     // 2.7.0 (#673)
  const [confirmText, setConfirmText] = useState<string | null>(null);
  const [mods, setMods] = useState<Modules>({ fundraisers: false, checks: false, donations: false, invoices: false });
  const [backupDays, setBackupDays] = useState("7");
  const [mode, setMode] = useState<string>("local");
  const [err, setErr] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const [restore, setRestore] = useState(false); // v1.4.1 CR-024
  const [help, setHelp] = useState(false);
  // 2.7.0: Light (default) or Dark while setting up; saved as the new Administrator's theme at Initialize
  const [theme, setTheme] = useState<"light" | "dark">("light");
  useEffect(() => { document.documentElement.dataset.theme = theme; }, [theme]);
  useEffect(() => {
    preAuthCsrf();
    api.get("/api/system/status").then((s) => setMode(s.mode || "local"), () => undefined);
  }, []);
  const go = (n: number) => { setErr(null); setStage(n); window.scrollTo?.(0, 0); };
  const next = (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    if (stage === 1 && a.password !== a.password_confirmation) { setErr(new Error("Password and confirmation do not match.")); return; }
    go(stage + 1);
  };
  const pickLogo = (file: File | undefined) => {
    setErr(null);
    if (!file) { setLogo(null); return; }
    if (!["image/png", "image/jpeg"].includes(file.type)) { setErr(new Error("Choose a PNG or JPEG file for the logo.")); return; }
    if (file.size > 2 * 1024 * 1024) { setErr(new Error("A logo may not exceed 2 MB.")); return; }
    const r = new FileReader();
    r.onload = () => { const url = String(r.result); setLogo({ name: file.name, b64: url.slice(url.indexOf(",") + 1), url }); };
    r.readAsDataURL(file);
  };
  const initialize = async () => {
    setErr(null);
    setBusy(true);
    try {
      const organization = Object.fromEntries(ORG_FIELDS.filter((k) => org[k].trim()).map((k) => [k, org[k].trim()]));
      await api.post("/api/system/initialize", {
        ...a, workspace_name: org.workspace_name, organization,
        required_documentation: { ...req, confirm_text: confirmText }, modules: mods,
        backup_warning_days: Number(backupDays || 0), logo_png_base64: logo?.b64 ?? null, admin_theme: theme,
      });
      onDone();
    } catch (x: any) {
      setErr(x);
      const field = x?.body?.errors?.[0]?.field;
      const s = FIELD_STAGE(field);
      if (s !== 6) setStage(s);
    } finally {
      setBusy(false);
    }
  };
  if (restore)
    return (
      <div className="center">
        <div className="card auth-card wide-auth">
          <RestorePanel wizard />
          <p><button type="button" className="linklike" onClick={() => setRestore(false)}>Back to creating a new organization</button></p>
        </div>
      </div>
    );
  const setF = (k: keyof typeof a) => (e: any) => setA({ ...a, [k]: e.target.value });
  const setO = (k: string) => (e: any) => setOrg({ ...org, [k]: e.target.value });
  const nav = (last = false) => (
    <div className="actions">
      {stage > 0 ? <button type="button" onClick={() => go(stage - 1)}>Back</button> : null}
      {last ? <button type="button" className="primary" disabled={busy} onClick={initialize}>{busy ? "Initializing…" : "Initialize"}</button>
        : <button type="submit" className="primary">Next</button>}
    </div>
  );
  const panel = (title: string, intro: ReactNode, body: ReactNode, last = false) => (
    <GuardedForm className="card auth-card wide-auth" onSubmit={next} aria-labelledby="init-title">
      <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
        <p className="muted" data-testid="setup-step" style={{ margin: 0 }}>Step {stage + 1} of {STAGES.length}</p>
        <button type="button" className="small" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}>{theme === "dark" ? "☀ Light" : "☾ Dark"}</button>
      </div>
      <ol className="setup-steps" aria-label="Setup steps">
        {STAGES.map((s, i) => <li key={s} aria-current={i === stage ? "step" : undefined} className={i === stage ? "current" : i < stage ? "done" : ""}>{s}</li>)}
      </ol>
      <h1 id="init-title">{title}</h1>
      <div className="muted">{intro}</div>
      <ErrorBox error={err} />
      {body}
      <p className="hint"><button type="button" className="linklike" onClick={() => setHelp(true)}>Help with this step</button></p>
      {nav(last)}
    </GuardedForm>
  );
  const summary: [string, ReactNode, number][] = [
    ["Administrator", `${a.admin_first_name} ${a.admin_last_name} (${a.admin_username}, ${a.admin_email})`, 1],
    ["Organization", [org.workspace_name, [org.address_line1, org.address_line2, org.city, org.state_region, org.postal_code, org.country].filter(Boolean).join(", "),
      org.phone, org.email, org.ein ? `EIN ${org.ein}` : ""].filter(Boolean).join(" · "), 2],
    ["Logo", logo ? logo.name : "None (can be added later)", 2],
    ["Required documentation", [
      `Audit Approval Documentation: ${req.require_approval_document ? "required" : "warning only"}`,
      `Audit Signoff: ${req.require_audit_signoff ? "required" : "warning only"}`,
      `Uncleared Transactions: ${req.require_cleared_to_close ? "required" : "warning only"}`].join(" · "), 3],
    ["Optional modules", MODULES.filter(([k]) => mods[k]).map(([, n]) => n).join(", ") || "None (can be turned on later)", 4],
    ["Backup reminder", Number(backupDays) ? `After ${backupDays} days without a backup` : "Off", 5],
    ["Theme", theme === "dark" ? "Dark (the button at the top; can be changed any time)" : "Light (the button at the top; can be changed any time)", 6],
  ];
  let view: ReactNode;
  if (stage === 0)
    view = panel("Welcome to PennyWarden",
      <p>This installation has not been set up yet. The next steps create your organization and its first Administrator, one topic at a time.
        Nothing is saved until you choose <b>Initialize</b> on the last step. No default credentials exist.</p>,
      <>
        <p>Moving an existing installation? <button type="button" className="linklike" onClick={() => setRestore(true)}>Restore from a backup instead</button></p>
        <p className="hint">Protect the application data directory (database, attachments and secrets): after setup, set up backups under System/About → Backups.</p>
      </>);
  else if (stage === 1)
    view = panel("Administrator account",
      <p>{mode === "local"
        ? "On this computer, the first user holds every role, so one person can run the organization's books. Other users can be added later under Users."
        : "On a server, the first user is the Administrator only: they manage users and settings and never see financial data. Add the financial users under Users afterwards."}</p>,
      <>
        <div className="row fields">
          <Field label="First name"><input required maxLength={60} autoComplete="given-name" value={a.admin_first_name} onChange={setF("admin_first_name")} /></Field>
          <Field label="Last name"><input required maxLength={60} autoComplete="family-name" value={a.admin_last_name} onChange={setF("admin_last_name")} /></Field>
        </div>
        <Field label="Username"><input required minLength={3} maxLength={64} autoComplete="username" value={a.admin_username} onChange={setF("admin_username")} /></Field>
        <Field label="Email address"><input required type="email" maxLength={254} value={a.admin_email} onChange={setF("admin_email")} /></Field>
        <Field label="Password"><input required type="password" minLength={12} autoComplete="new-password" aria-describedby="pw-req-init" value={a.password} onChange={setF("password")} /></Field>
        <Field label="Password confirmation"><input required type="password" autoComplete="new-password" value={a.password_confirmation} onChange={setF("password_confirmation")} /></Field>
        <PasswordChecklist id="pw-req-init" password={a.password} context={{ username: a.admin_username, confirm: a.password_confirmation }} />
      </>);
  else if (stage === 2)
    view = panel("Organization details",
      <p>Your organization's name is required. The address, phone, email and EIN appear on letters, invoices and reports; leave any of them empty and
        add them later under System/About → General.</p>,
      <>
        <Field label="Organization name"><input required maxLength={120} value={org.workspace_name} onChange={setO("workspace_name")} /></Field>
        <Field label="Address line 1"><input maxLength={200} autoComplete="address-line1" value={org.address_line1} onChange={setO("address_line1")} /></Field>
        <Field label="Address line 2"><input maxLength={200} autoComplete="address-line2" value={org.address_line2} onChange={setO("address_line2")} /></Field>
        <div className="row fields">
          <Field label="City"><input maxLength={100} value={org.city} onChange={setO("city")} /></Field>
          <Field label="State / region"><input maxLength={100} value={org.state_region} onChange={setO("state_region")} /></Field>
          <Field label="Postal code"><input maxLength={20} value={org.postal_code} onChange={setO("postal_code")} /></Field>
        </div>
        <Field label="Country"><input maxLength={100} value={org.country} onChange={setO("country")} /></Field>
        <div className="row fields">
          <Field label="Phone"><input maxLength={40} type="tel" value={org.phone} onChange={setO("phone")} /></Field>
          <Field label="Organization email"><input maxLength={254} type="email" value={org.email} onChange={setO("email")} /></Field>
          <Field label="EIN" hint="9 digits, e.g. 12-3456789."><input maxLength={10} value={org.ein} onChange={setO("ein")} /></Field>
        </div>
        <Field label="Logo (optional)" hint="PNG or JPEG, at most 2 MB. Used on letters, envelopes, invoices and reports; more versions can be added later.">
          <input type="file" accept="image/png,image/jpeg" onChange={(e) => pickLogo(e.target.files?.[0])} data-testid="setup-logo" />
        </Field>
        {logo ? <p><img src={logo.url} alt="The chosen logo" style={{ maxHeight: 60, maxWidth: 240 }} /> <button type="button" className="linklike" onClick={() => setLogo(null)}>Remove</button></p> : null}
      </>);
  else if (stage === 3)
    view = panel("Required documentation",
      <p>What must be in place before a Fiscal Year can be approved or closed. Leave these checked unless your organization has no audit body that
        produces these documents. You can change them later under System/About → General.</p>,
      <RequiredDocsChecks value={req} onChange={(nx, text) => { setReq(nx); if (text !== undefined) setConfirmText(text); }} />);
  else if (stage === 4)
    view = panel("Optional modules",
      <p>Turn on only what your organization uses; each can be turned on or off later under System/About → General. Turning one off hides it and
        keeps what was set up.</p>,
      <>{MODULES.map(([k, name, text]) => (
        <div key={k}>
          <label className="check"><input type="checkbox" checked={mods[k]} onChange={(e) => setMods({ ...mods, [k]: e.target.checked })} /> {name} module</label>
          <p className="hint">{text}</p>
        </div>))}</>);
  else if (stage === 5)
    view = panel("Backups",
      <p>A backup copies your data (database, attachments and settings) so it can be restored after a lost disk or a mistake. PennyWarden reminds
        Administrators when no backup has been made for a while. After setup, make backups or a schedule under System/About → Backups.</p>,
      <Field label="Remind Administrators after this many days without a backup" hint="0 turns the reminder off (not recommended). 7 is the default.">
        <input type="number" min={0} max={365} required value={backupDays} onChange={(e) => setBackupDays(e.target.value)} />
      </Field>);
  else
    view = panel("Review and initialize",
      <p>Check your choices. <b>Initialize</b> creates the organization and the Administrator with them; then you choose your security questions
        {mode === "server" ? " (after setting up two-step verification)" : ""}.</p>,
      <dl className="dl" data-testid="setup-review">
        {summary.map(([k, v, s]) => (
          <div key={k} style={{ display: "contents" }}>
            <dt>{k}</dt><dd>{v} {s !== 6 ? <button type="button" className="linklike" onClick={() => go(s)} aria-label={`Change ${k}`}>Change</button> : null}</dd>
          </div>))}
      </dl>, true);
  return (
    <div className="center">
      {view}
      {help ? <Suspense fallback={null}><SetupGuide chapter={HELP[stage][0]} page={HELP[stage][1]} onClose={() => setHelp(false)} /></Suspense> : null}
    </div>
  );
}
