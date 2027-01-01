# Changelog

Versions are `Breaking.Major.Minor` from 1.6.0 (docs/branching.md).

## 2.7.1 — unreleased
Reports can be final before the year is closed.

### Fiscal Years
- **Finalize for Reporting** (#729). When a year is over but can't be closed yet, for example because the audit is later in the
  month, a Budget Manager can finalize it from its page. Its Annual report and presentation then say *Final* instead of
  *Preliminary*. Amounts, budgets, dates, types, check numbers and invoice numbers are locked and nothing new can be recorded in
  the year; notes, descriptions, entities, clear dates and attachments stay open.
- **Reopen for changes** (#729) unlocks a finalized year, with a reason that goes to the audit log. Later Quarterly, Annual, Audit
  and Close reports then have a **Changes since finalized** section or slide: the totals before and after, and every changed
  figure since the year was first finalized.
- The Annual report of a closed year now says *Final* too.
- Database: migration `0098_finalize_for_reporting`.

### Reports
- In the Audit and Close reports, *Balance changed after close* printed an unreadable character between the old and the new
  balance. It now reads "to".

## 2.7.0 — 2026-12-31
A new-year release: easier budget planning for the next year (moving, renumbering and rejecting budgets), a setup in short steps,
a choice of which documents are required, more ways to repeat and complete reminders, clearer board reports, and the monthly
dependency update with React 19 and TypeScript 7.

### Setup
- **The first start is now a few short steps, one topic each** (#683), so each choice gets read: Welcome (or restore a
  backup) → Administrator account (saying who this account is on a computer or a server) → Organization details
  (address, phone, email, EIN and an optional logo) → Required documentation → Optional modules → Backups (the
  reminder) → Review. **Nothing is saved until Initialize**, which saves everything together; a choice that can't be
  saved saves nothing and goes back to its step. **Back** and **Change** fix anything; each step has **Help with this
  step**, which opens its user guide page. A **Light / Dark** button (Light by default) sets the theme while setting up,
  and the new Administrator keeps it.
- The user guide's *The first start* is rewritten step by step, with a picture of each step.

### Website
- **The README and website pictures are retaken** (#688): `scripts/readme_screenshots.mjs` is brought up to date with
  the demo's sign-ins and pages, now also takes the Invoices and *What's new* pictures, and reports any picture it
  can't take. Retaking the pictures is now a step before each feature release (`docs/branching.md`). The private test
  data set's reminders use the 2.7 repeat patterns and role assignment.
- **pennywarden.org** has a *What's new* section: the 2.7 reminders, Required documentation and the step-by-step setup,
  with new pictures from the made-up demo organization, plus what 2.5 and 2.6 added. The demo organization gains a few
  reminders with the new repeat patterns.

### Reports
- **The Quarterly / Annual report and presentation show proceeds received for earlier events** (#724): a fair's check that
  arrives in the next Fiscal Year is listed in the year it arrived, apart from that year's fundraiser figures. An event still
  waiting for its proceeds says so.
- **The Quarterly / Annual report no longer counts extra income as "over budget"** (#720). *Expenses over budget* counts only
  overspent expense budgets, and names sub-budgets that are over.
- **Budget cheat sheet** (#711): the year's budget IDs and names on one page, to keep beside the register.

### Budgets
- **Move a budget under another one** (#702). In a Draft year, **Move to another budget…** makes a budget a sub-budget of
  another. Its amount, transactions, events, reminders and earlier years go with it, and the main budget's amount goes up to
  match. A sub-budget made by hand can be linked to its earlier separate budget with **Continues**.
- **The Budget Review keeps a moved budget's history** (#702): its earlier years show on the sub-budget (*as 53 Trap
  Shoot*). For years when the main budget had no sub-budgets, its amounts show on **Other** (*as 51 Fundraisers*), which is
  then listed first, and the main budget shows "—".
- In the Budget Review, *included in …* names a budget as it is in the report's own year, so a renumbered or moved budget can
  be found on the report (#702).
- The **History** of an Other shows its earlier years, from when its main budget had no sub-budgets (#702).
- The **Budget proposal** compares moved budgets with their own last year, in the PDF and the presentation (#702): *50-03 Trap
  Shoot (as 53 Trap Shoot)*. Last year's amounts of a main budget that had no sub-budgets are on its **Other**.
- The Budget Review's main budget rows are readable in dark mode (#703).
- **Rejected budgets no longer clutter the year** (#704). Once a Fiscal Year is approved, its rejected budgets are hidden on
  the Budgets and Fiscal Year pages; **Show rejected** brings them back with the requested amount and the reason. One with
  transactions always shows. They aren't copied into a new year.
- **The Budget Review lists a budget only for the years it was valid** (#704). One rejected in the chosen year shows as
  *Not in FY2027, last FY2026* if an earlier year had it, and a past year it was rejected in shows "—". The Budget proposal
  lists it under *Not in FY2027* too.
- A rejected or inactive budget of a Draft year can be deleted from its row menu (Budget Admin).
- **Change a Draft budget's ID** (#700). Editing a Draft budget or sub-budget now includes its ID; renumbering a budget
  renumbers its sub-budgets with it. Transactions, history and the *Continues* link stay with the budget. Approving
  fixes the ID.
- **The period report compares a renumbered budget with the one it continues** (#700). Last year's figures were matched by
  Budget ID only; the *Continues* link now comes first.

### Events & Fundraisers
- **Print the Cash count sheet without a fundraiser** (#712): choose *Blank (no fundraiser)* to keep spare sheets; the name and
  date are filled in by hand.

### Required documentation
- **An organization can choose which documents are required to approve and close a Fiscal Year** (#673). New in
  System/About → General and on the setup screen: **Budget Approval** — Audit Approval Documentation; **Fiscal Year
  Closure** — Audit Signoff and Uncleared Transactions. All three are checked by default, which works as before.
  Unchecking one turns its blocker into a warning, for a small organization with no audit body.
- A year approved or closed without a requirement records it; the Fiscal Year page, the Close report and the Audit
  Log say so. The Fiscal Year page's "Required…" notes follow the settings.
- Unchecking Uncleared Transactions shows a strong warning and needs **ALLOW UNCLEARED** typed to confirm. A transaction
  left uncleared at closing can still get its Clear/Post Date once (**Set clear date…** in the register); nothing else
  about it can change.
- Database: migration `0096_required_documentation`.

### Fiscal Years
- **Edit a Draft Fiscal Year** (#698). A Budget Manager can correct a Draft year's identifier and dates with **Edit…** on
  its page. Dates that leave a gap, overlap another year or leave the year's transactions outside it ask for
  confirmation. Approving still locks the name and dates.
- **A typed "FY" is dropped** (#698): `FY2027` and `2027` both create **FY2027** (it used to become FYFY2027). A Draft
  year already named that way can be corrected with **Edit…**.

### Reminders
- **More ways to repeat an organization reminder** (#642): on a weekday of the month (the first to fourth, or the
  last — e.g. the fourth Friday), on certain days of the week (e.g. every Monday and Thursday), or on the last day of the
  month, each every N months or weeks. A repeating reminder can now **end after a number of times**, as well as on a
  date. **Weekdays only** moves a reminder that falls on a Saturday or Sunday to the Friday before (that one only; it
  shows the same number of days ahead). The reminder says its pattern in words. Database: migration
  `0097_reminder_repeat_patterns`.
- **A repeating reminder's budget or Fiscal Year link follows the years** (#626). Each new occurrence links to the
  budget that continues the linked one in the occurrence's Fiscal Year (Historic Budget Traceability), even when it was
  renumbered or renamed, and a Fiscal Year link moves to that year. If that year isn't created yet, the link moves when
  it is; if no budget in it continues the linked one, the reminder shows a warning until one does. Each move is in the
  audit log.
- **Web links in reminders** (#625). Web addresses typed in a reminder's details, steps or resolution note are
  clickable, and a reminder can have a **Links** list (a label and a web address each, up to 10). Only https:// and
  http:// addresses are linked; links open in a new tab. Web links sit beside the existing link to a Fiscal Year,
  budget or account, and repeating reminders copy them to the next occurrence.
- **Fill in a reminder after it's shown** (#627). A Due or resolved reminder's details, link and web links can be
  changed (**⋯ → Edit details and links…**); its title, dates and repeat still can't. On a repeating reminder, what's
  added while Due carries to the next occurrence; a change after resolving isn't copied, and the dialog says so.
- **The Dashboard's reminders have the same ⋯ actions as All reminders**: edit details and links, add or edit steps,
  resolve (#627).
- **Attachments when resolving a reminder** (#628): the filed form, a confirmation, a receipt (PDF, JPG or PNG, 5 MB
  each), in the Resolve dialog or added later. Kept with the reminder only: not in any report and not copied to the
  next occurrence.
- **See reminders coming up** (#641). Under **My account → Reminders**, choose how many months ahead (1–12) to show
  reminders that aren't Due yet: they appear on a new **Upcoming** tab. The tab for further-out reminders is now called
  **Scheduled**. Off (the default) hides Upcoming. Register Users see organization reminders in their own Upcoming
  window, read-only; Budget Users and Auditors now also see resolved organization reminders. Editing still depends on
  the role, not the tab.
- **Resolved reminders by date** (#644): the Resolved tab shows the last 3 months, and **Resolved in** switches to the
  last 6 or 9 months, a Fiscal Year (this, last, the year before) or All.
- **A reminder for one role** (#643). Budget Managers can set *Who it's for* on an organization reminder: Everyone or one
  role. It's then Due, in the bell and on the Dashboard only for that role, and that role resolves it — Budget Users
  and Auditors included, for reminders assigned to them. Budget Managers find the others under **Show → Assigned to
  others**; Auditors see every resolved organization reminder.

### Demo
- **A demo reset that fails now says so** on the page instead of reloading as if it had worked (#243). The end-to-end
  test of the demo now waits for the reset to finish and reports the demo server's log if signing in fails.

### Dependencies
- **Web page:** React 18.3.1 → 19.3.1, React DOM 18.3.1 → 19.3.1 (#598). `THIRD-PARTY-NOTICES.txt` is
  regenerated.
- **Server:** FastAPI 0.165.1 → 0.168.5, Starlette 1.10.0 → 1.11.2, Uvicorn 0.55.0 → 0.58.0, python-multipart
  0.0.34 → 0.0.37, pypdf 7.3.1 → 7.4.2, pypdfium2 5.15.2 → 5.16.0, ReportLab 5.1.3 → 5.2.0, XlsxWriter 3.3.5 → 3.3.7,
  google-re2 1.1.20251105 → 1.1.20261208, PyOTP 2.12.4 → 2.12.5.
- **Build tools** (not shipped): TypeScript 5.9.3 → 7.1.2, @types/react 18.3.12 → 19.3.4, @types/react-dom 18.3.1 →
  19.3.0, Vite 8.4.1 → 8.4.6, @vitejs/plugin-react 6.3.1 → 6.4.0, Playwright 1.65.2 → 1.66.1, pytest-xdist 3.8.0 →
  3.9.0.

## 2.6.2 — 2026-12-28
A security hotfix: es-toolkit 1.54.0.

### Security
- **CVE-2026-144776** (GHSA-mc5p-3gj7-h877) in **es-toolkit** (used by the charts), fixed in **1.53.1**: crafted options
  to its `template` function could run arbitrary JavaScript in the page. PennyWarden doesn't call that function, but
  the vulnerable code shipped in the page's bundle.

### Dependencies
- es-toolkit 1.52.0 → 1.54.0. `THIRD-PARTY-NOTICES.txt` updated.

### Build
- The security check accepts reviewed exceptions (`scripts/audit-exceptions.txt`) for an advisory with no fix that
  doesn't apply, each with a review-by date. First entry: Pillow CVE-2026-137940 (ImageMath only; not used by
  PennyWarden; no Pillow fix yet), review by 2027-01-31.

## 2.6.1 — 2026-12-15
A security hotfix: pypdf 7.3.1.

### Security
- **GHSA-qhwx-25gm-r8w7** (no CVE assigned) in **pypdf**, fixed in **7.3.1**: a crafted PDF could make PennyWarden use
  a lot of memory when its named destinations are read, as when an attached PDF is added to an Audit or Close report.
  pypdf 7.3.1 also limits the work done on a PDF's /ToUnicode maps and outlines.

### Dependencies
- pypdf 7.2.0 → 7.3.1. `THIRD-PARTY-NOTICES.txt` updated.

## 2.6.0 — 2026-12-11
Invoices and donations in the Audit and Close reports, a Roles and responsibilities page in the user guide, the
monthly dependency update, and the email security fix first prepared as the 2.5.1 hotfix (2.5.1 was not released on
its own).

### Reports
- **Invoices and donations in the End of Year Audit and Fiscal Year Close reports (#609).** When the year has invoices
  or donations, each gets a section after the transactions (and the events), between start and end pages that state
  its page range:
  - **Invoices:** every invoice dated in the year or with a payment, refund, credit, write-off or void in it, each
    payment with its transaction and the page where it's printed; open at the year's end; a check that every invoice
    number is accounted for; and an *Invoiced Income tie-out* listing any line on an Invoiced Income budget that isn't
    linked to an invoice. A payment counts in the year of its deposit, so an invoice paid in the next year appears in
    both reports.
  - **Donations:** each donation with its money (transaction and page), items, purpose and goods or services given;
    receipts printed, with a check that every receipt number is accounted for; cancelled donations; money still
    awaiting a deposit.
  - Each transaction's page now says what it's **linked to** (the invoice or the donation), so the trail runs both ways.
  - A single-account Audit report shows only that account's invoices and donations.
- **Module sections follow the records, not a switch.** Events & Fundraisers, Invoices and Donations are always in
  these reports when the year has their records — the *Include fundraisers* option is gone — and stay in even if the
  module is turned off later (the report notes that it's off). The separate *Non-cash donations received* and *Open
  invoices* pages moved into the new sections; the open invoices are now in the Audit report too.
- **Table of contents for the End of Year Audit and Fiscal Year Close reports (#623).** An *Include table of
  contents* option, on by default (also in the copy kept when a Fiscal Year closes), lists where each part starts: the
  Fiscal Year Review, Fiscal Year documents, budgets, each account, the events, invoices and donations sections and the
  signature page. It's printed after the last page, numbered i, ii…, and not counted in the report's pages, so the
  report's page numbers match the PDF's; move it after the title page when printing if you prefer. Its lines link to
  their pages, and the PDF has bookmarks for the same parts (and each event).
- **Invoice reports, typing a date by hand** (Sales tax collected, Invoice register, Sales by product/category,
  Payments, write-offs, and the as-of reports): typing a date showed "Choose the period" beside the report, because a
  request sent while the box was still empty answered after the finished one. The report now waits for complete
  dates ("Enter the full From and To dates", with Open and the downloads off until then), and an answer for options
  changed since is ignored. The date picker was never affected.

### User guide
- **Roles and responsibilities (#610):** a new page under *Users* explains why PennyWarden separates duties; the three
  security domains; that on a **server** an account belongs to exactly one domain (an Administrator can't also be a
  Financial user or an Auditor, and a Financial user can't also be an Auditor) while a **local install** may combine
  them; the add-on roles; and what each role can do, with a *who can do what* table that is checked against the
  permissions the server enforces. *Who does what*, *Managing users* and the New user / Edit user form link to it.

### Security
- **Email errors no longer echo the mail server's reply (CodeQL code-scanning alerts #16–#18).** When sending an
  invoice, a statement or the test email fails for an unusual reason, the message shown is now fixed wording chosen
  by the kind of failure (refused, temporarily refused, sender refused), not the error text itself. The mail server's
  exact reply is written to the server log for the administrator. The common failures (wrong password, unreachable
  server, timeout and so on) read as before.

### Dependencies
- **Python packages:** FastAPI 0.162.7 → 0.165.1 (configurable limits for request bodies and form parsing),
  pydantic 2.14.3 → 2.14.4, SQLAlchemy 2.1.8 → 2.1.10, python-multipart 0.0.33 → 0.0.34, ReportLab 5.1.0 → 5.1.3,
  XlsxWriter 3.3.1 → 3.3.5, Uvicorn (the web server) 0.54.0 → 0.55.0, a few packages they use, and PyOTP 2.10.0 →
  2.12.4. PyOTP 2.12 first refused authenticator keys shorter than 112 bits, then (2.12.4) accepts 80 bits again but
  warns about keys under 128 bits. PennyWarden accepts a key you bring along from another authenticator down to 80 bits
  (16 characters, as since 2.2.0), so existing two-step verification keeps working, and the short-key warning (which
  you see when setting the key up) isn't repeated in the server log at every sign-in. `THIRD-PARTY-NOTICES.txt` is
  regenerated.
- **pypdf 6.21 → 7.2** (a major version, from #598), which joins the report pages and the PDF attachments shown in
  the Audit and Close reports. Nothing changes in the reports; attached PDFs, including rotated ones, are drawn as
  before.
- **Web page:** Recharts 3.10.1 → 3.11.3 (the dashboard and report charts).
- **Build tools** (not shipped): Vite 8.3.8 → 8.4.1, @vitejs/plugin-react 6.3.0 → 6.3.1, Playwright 1.65.1 → 1.65.2
  and HTTPX 0.28.1 → 0.29.0 (used by the tests only).

## 2.5.0 — 2026-11-23
Events whose proceeds are paid later, shorter Audit / Close reports and a budget proposal presentation. The monthly
dependency update planned as 2.4.2 is part of this release.

**Upgrading:** two database migrations (`0090_late_proceeds`, `0091_reminder_resolution_link`), applied automatically.

### Events & Fundraisers
- **Proceeds paid later (#588).** An event run with an outside organization that pays months later — a county fair
  in August whose fair board sends the check the next April — can be marked **Proceeds paid later**, with the expected
  payer and month. Until someone marks **All proceeds received** it is **Awaiting proceeds**: listed on the Dashboard,
  shown as *Proceeds pending* in its reports, and never *Final*, even after its Fiscal Years close. The check is entered
  as a normal deposit in the year it arrives (any Income budget); saving it from the expected payer asks whether it is
  the event's proceeds, or **Add received proceeds…** links it from the event. A linked deposit counts with that event
  only, in the event's own year, and the fundraising report of the year it arrived lists it under *Proceeds received
  this year for earlier events*. Waiting never holds up closing a year.
- **Events in closed years (#588).** A Budget Manager can now set up an event dated in a Closed Fiscal Year and choose
  that year's budgets, to load past events — reporting only; nothing financial changes.

- **A Fundraiser no longer needs an Expense budget.** The type follows the main direction of the money: a
  Fundraiser needs an **Income** budget in each Fiscal Year it uses (Expense optional — working a fair another
  organization runs may have no expenses), an Event an **Expense** budget (Income optional). 2.4.0 required both for a
  Fundraiser.
- **Earlier events are easy to find.** The Events year list adds **Earlier — before the first Fiscal Year**: events
  dated before the first Fiscal Year (such as last year's fair, before PennyWarden) until a deposit is linked to them.

### Reminders
- **What resolved a reminder (#594).** Resolving a reminder can link the register transaction or the event that
  resolved it; the resolved reminder shows it as a link that opens it. The link can be added, changed or removed later
  by whoever can resolve the reminder, and every change is audited.

### Reports
- **Shorter event sections in the FY Audit and Close reports (#589).** Each event still lists every one of its
  transactions, now with the **page** of the report where that transaction's details and receipts are printed. The
  receipts are no longer printed a second time under the event, so most events take a page or two instead of many. A
  transaction from another Fiscal Year says which year's report holds it. The event's own documents (flyers, permits,
  count sheets) are still printed, and the standalone event audit report is unchanged.
- **Budget proposal (#590).** A new report for Budget Managers presents a Fiscal Year's budgets for approval, as a PDF
  and a presentation: each budget with last year's budget, last year's actual (projected to the year end while that
  year is still running), the proposed amount and the change. Renamed or renumbered budgets stay one line through
  their *continues from* link; new budgets and budgets dropped since last year are shown as such. A Draft year is
  titled *Proposed*, an Approved year *Approved*. In the **Annual** report, Budget Managers can add next year's
  proposal after the year's review, so one PDF and one presentation cover the year-end meeting.

### Printing
- **Report footers are no longer cut off when printed.** The footer (report name, page number, footer text and the
  small logo) was drawn about 0.14 in from the bottom edge, inside the strip most printers can't print, so printing
  from Chrome on Windows cut it off. Every PDF report's footer now sits 0.4 in from the bottom and the sides, with the
  page content ending above it. This covers the audit and close reports, the event and fundraising reports, the
  Quarterly / Annual report, the budget reports, the donation statements, the invoice reports and the audit log
  export.

### Dependencies
- **Python packages:** FastAPI 0.162.0 → 0.162.7 (fixes for cleaning up a request's dependencies when the request is
  cancelled) and pypdfium2 5.15.0 → 5.15.2 (closes cleanly when the application stops). `THIRD-PARTY-NOTICES.txt`
  is regenerated for them.
- **Build and test tools** (not shipped in the packages): Playwright 1.65.0 → 1.65.1, and **Vite 6 → 8** with its
  React plugin 4 → 6. Vite 6 now only receives security fixes; Vite 8 builds the screens with its new, much faster
  bundler (Rolldown) and the React plugin no longer needs Babel. The screens themselves don't change.

## 2.4.1 — 2026-11-14
Product page and README update for 2.4.0. No database migration and no change to the application; going back to
2.4.0 is just reinstalling it.
- **pennywarden.org shows what is new in 2.4.** The page still highlighted 2.1. It now leads with the Invoices module,
  has an **Invoices** section with two screenshots next to Payments, and mentions Events & Fundraisers, reminders with
  steps, emailed donation receipts, the Reports catalog and help on every screen. The README's "New in" box, feature
  sections and feature table are brought up to date the same way.
- **2.4.0 release notes:** the opening line and the first Invoices entry still described the Invoices module as it
  was in an early test build; both now describe the released module.

## 2.4.0 — 2026-11-14
PennyWarden 2.4.0 adds the optional **Invoices** module, Events & Fundraisers, reminders with steps, one organization
logo for everything that prints, and the user guide built into the app.

### Invoices
- **The Invoices module and the Invoice Manager role (#251).** An Administrator turns on **Invoices** under
  System/About → General (off by default; audited). A new Financial role, **Invoice Manager**, decides what is billed;
  give it under Users, alone or with the other Financial roles (never with Administrator or Auditor). The
  **Invoices** page explains who does what, and **Invoices Setup** (Administrator) holds numbering, terms, custom
  fields and the invoice PDF.
- **Invoices (#253).** Invoice Managers create invoices for a customer (an entity) from catalog products: enter the
  quantity, and the product's description and price are copied onto the line. Discounts - a fixed amount or a
  percentage, on a line or the whole invoice - need a reason that is printed on the invoice; a whole-invoice discount
  is spread over the lines' budgets. Sales tax (one rate per invoice) is added on taxable lines after discounts.
  Totals are calculated to the cent.
- **Numbers** follow the pattern set in **Invoices Setup** (for example `INV-{YYYY}-{SEQ:4}` → INV-2027-0042); one
  sequence that never restarts, and a number is never reused - not even after a void. Setup also holds the default
  terms (due date) and notes, and a test print with sample data.
- **Custom fields** (Invoices Setup): the Administrator adds fields to invoices or to their lines - text, number,
  date or a pick-list - each required or not and shown on the PDF or not. A field no longer needed is retired; values
  already entered stay.
- **Mark as sent** keeps the invoice's PDF with it. A sent invoice is changed by **Revise**: the same number with
  -R1, -R2…, and every earlier PDF stays attached. **Void** (with a reason) is for an invoice with no payments.
  A **write-off** is requested by the Invoice Manager with a reason and approved or rejected by a Budget Manager
  (*Write-off pending* until then; *self-approved* when one person holds both roles). Void and write-off change no
  budget or balance. Everything is in the audit log. Register Users, Budget Managers, Budget Users and Auditors can
  view invoices.
- **Invoice PDF template (#253).** **Invoices Setup → Invoice PDF**: the Administrator chooses the font, an accent
  color, the logo and where it goes, the letterhead and *Bill to* lines, the title, which columns the line table shows
  (and their order and headings), whether invoice fields, terms and notes print, and a footer - with {VARIABLES} for
  the organization, the customer and the invoice (e.g. `{INVOICE.BALANCE}`). A live preview with sample data shows
  each change. Paid amounts and the balance due print on partly paid invoices.
- **Email invoices and statements (#249).** An Administrator sets the outgoing mail server under System/About →
  Settings → **Email** (server, port, security, user name, password, sender) and sends a test email. The password is
  stored encrypted and never shown again (leave the field empty to keep it). Invoice Managers then use **Email…** on a
  sent invoice, or *Email to the customer…* on the Customer statement report: the customer's address, a subject and a
  message are filled in and can be changed; one click sends one email with the PDF. Nothing is emailed
  automatically. Every email (and any failure) is listed on the invoice and in the audit log.
- **Batch invoicing (#248).** **New batch…** on the Invoices page: choose the customers (search, *Choose all shown*)
  and the lines and dates once; one draft invoice is created for each customer. The batch page lists them - open and
  change any one on its own - then **Mark all drafts as sent** and print them as one **Combined PDF**.
- **Invoice reports (#255).** **Reports** has an **Invoices** group: *Open invoices*, *Aging* (current, 1–30, 31–60,
  61–90, over 90 days), *Customer statement* (PDF), *Sales tax collected* (charged and collected per rate),
  *Invoice register*, *Sales by product / category* (or Income budget) and *Payments, write-offs, discounts and
  refunds* (self-approved write-offs marked) - on screen, as PDF and as CSV, with Recently run and deep links like
  the other reports. Invoice Managers, Register Users, Budget Managers, Budget Users and Auditors can run them (not the
  Administrator); Invoice Managers now have **Reports** in their menu for these.
- **Overdue invoices:** a dashboard section for everyone who can view invoices, and reminders for Invoice Managers on
  the Invoices page from the due date plus a number of days the Administrator sets in Invoices Setup (default 0).
- The **Fiscal Year Close** report lists invoices still open at the year's end (for information; they don't prevent
  closing), and the restore re-entry report lists invoices created after the backup.
- **Payments (#254).** A Register User records a payment from the invoice (**Record payment…**): one deposit,
  spread over the invoice lines' Invoiced Income budgets and the sales tax; the invoice becomes *Partly paid* or
  *Paid*. An existing deposit on an Invoiced Income budget can be linked instead (**Link a deposit…**, Invoice
  Manager or Register User); a payment from someone other than the customer asks for confirmation. More than the open
  balance is an **overpayment** (confirmed first) that a Register User can **refund** - the only withdrawal allowed on
  an Income budget, and it reduces that income. While the module is on, a deposit on an Invoiced Income budget can't
  be entered directly in the Register, and a linked line keeps its amount and budget until a Register User unlinks it
  on the invoice (moving it to another budget). Voiding a payment in the Register re-opens the invoice. A revised
  invoice can't total less than what has been paid, and an invoice with payments can't be voided.
- **Product catalog (#252).** On the **Invoices** page Invoice Managers keep the products the organization bills for
  (name, code, description, unit price, unit type, category, taxable, and the Invoiced Income budget the money goes
  to), the sales **tax rates** (with their Invoiced Income budget), **unit types** (Each, Hour, Day, Week, Month,
  Year to start with) and **categories**. A built-in **Discount** item is ready for invoices. The budget list offers
  only Invoiced Income budgets, by code and name. Nothing is deleted: entries are inactivated and can be restored;
  every change is in the audit log. Budget Managers, Budget Users and Auditors can see the catalog. A product whose
  budget isn't continued into the current Fiscal Year shows **Needs budget**.
- **Separation of duties:** the Budget Manager decides budgets, the Invoice Manager what is billed, the Register User
  receives the money, the Auditor reviews. One person may hold several roles; System/About → **Security** lists any
  account holding Budget Manager + Invoice Manager + Register User (information only).
- An **Invoice Manager** sees the Register read-only (and its transaction documents), and creates and edits customer
  entities - not Financial Institutions, budgets, Fiscal Years, the Dashboard or reports.
- **Invoiced Income budgets (#250).** A Budget Manager can mark an Income budget as **Invoiced Income** (budget row
  menu → *Mark as Invoiced Income*); its sub-budgets and Other carry it. It is shown with a 🧾 *Invoiced income* label
  on the budget lists and in the Audit / Close report, and copying the budget into a new Fiscal Year keeps it. On an
  Approved budget it can be changed only after unlocking the budget with a reason. Each change is in the audit log.
  The budget still counts as income everywhere; the designation is groundwork for the Invoices module later in 2.4.0
  and has no effect on the Register until that module is turned on.
- **Invoice PDF setup polish (#477–#480).** The letterhead and Bill to lines are listed one per row (Remove, + Add
  line), and every text suggests `{VARIABLES}` as you type, as on the cover letter. The logo can go **left**,
  **center** (between the letterhead and the title) or **right** (now at the right margin, over the title). Invoices
  get **fold marks** (front or back) and the **#10 double-window layout** (letterhead and Bill to in the windows, the
  invoice below the first fold; the preview draws the windows), as on the cover letter. The line-table columns line
  up in a grid and can be **dragged** into order (↑/↓ stay for the keyboard).
- **Next invoice follows the pattern as you type (#481)**, or says what is wrong with it, before you save.
- **Category defaults (#483, #486).** A product category can have an **Invoiced Income budget** — its products use it
  unless they have their own, and changing it moves them too — and a **product code pattern** such as
  `MBRSHP-{YY}-{SEQ:4}`. On the product form **Category comes first**: picking it fills in the next code (editable)
  and offers the category's budget. Each category counts its own numbers, starting again each year when the pattern
  shows the year; a number is used only when a product is saved with it, and a code already in use is skipped.
- **Tax groups — several taxes per item (#487).** Sales tax is no longer one rate per invoice. The Invoice Manager
  sets up **tax rates** (name, %, budget), groups them into **tax groups** (for example *Lodging* = Hotel tax +
  State tax, *Food* = Food tax) and picks a **tax group on each product** (none = not taxed; it replaces the
  *Taxable* box). Each line is charged every rate of its product's group; each rate is worked out once per invoice
  on its own lines, shown on its own total line and on the PDF, and paid into its own budget. A night and a meal
  billed together show three taxes on two lines. Changing a rate or a group reaches drafts (and revisions) when they
  are saved or sent; sent invoices keep what they were sent with. The Sales tax collected report lists each rate.
- **Tax-exempt customers (#485).** An entity can be marked **Tax-exempt customer**, with an optional exemption
  certificate number. Invoices to it charge no sales tax on any line, and the PDF says *Tax exempt — certificate
  #…*. Turning it on or off reaches drafts (and revisions) when they are saved; sent invoices keep their tax. There is
  no per-invoice override: change the entity.
- **Custom fields for chosen products (#484).** The Administrator can define a field *on lines of chosen products*
  (for example **Serial number**); the Invoice Manager ticks it on those products in the catalog. It is asked on each
  invoice line that uses such a product — required if the field says so — and prints after the line's description
  when *show on PDF* is on.
- **Payment stub on invoices and statements (#522).** Invoices Setup → Invoice PDF can add a **payment stub** the
  customer detaches and returns with their payment: below a dashed cut line on the invoice's last page (a page of its
  own when there's no room), with the invoice number in large type, the dates, the customer and customer number, the
  amount due, an Amount enclosed line, and who to pay and where to mail it (from the organization profile, editable),
  optionally placed for a #9 return envelope window. Customer statements have their own stub setting, listing the open
  invoices. Off until turned on.
- **Restore settings piece by piece (#535).** In **What to restore**, Invoices Setup, Email (the mail server),
  Organization logos and Signers are now sections of their own (they were part of General and Payments Setup). If a
  restored Payments or Donations Setup names a signer that isn't in the restored signer list, that choice is cleared
  and the restore says so; the next invoice number always follows the highest invoice, so no number is used twice.
- **Reports open with their defaults (#528).** A report opened from the Reports catalog starts with its usual choices
  (today's date, this month, the current Fiscal Year) instead of your last run's - which left newer invoices out of
  the invoice reports. **Recently run** still opens a report with that run's choices; a run "to today" (or "as of
  today", or from the first of the month) reopens to the current day. Dates the screens fill in (a new invoice, a
  payment, report periods) are your calendar date; before, they could show tomorrow in the evening.
- **Email donation receipts and statements (#539).** With the mail server set up (the one Invoices use), donation
  receipts and year-end statements have an **Email…** button (none when email isn't set up). The email starts from a
  subject and message set in Donations Setup and goes to the donor's address; sending issues the receipt or statement
  just as printing does. Invoices Setup and Donations Setup can each have their own **Reply-To** and **From name**
  (empty uses the Email setup's), for example invoicing@… and donations@….
- **Link a donation to a deposit already in the register (#562).** A donation recorded on the Donations page
  before the money arrived can now be linked to a deposit that was entered in the register, instead of only through
  **Create transaction**. Open the donation and use **Link a deposit…** on its line (the donor's deposit lines are
  listed), or in the register's **Donation receipt…** choose the donation beside the ticked line: it starts on the
  donor's awaiting donation of the same amount and warns when a donor has one awaiting. The donation takes the
  deposit's amount (you confirm when it differs) and its printed receipts go with the deposit. If the line was
  already ticked as a donation with its own receipt, linking it (confirmed) makes that receipt void, so the donor
  doesn't keep two receipts for one gift.
- **What happens to an overpayment (#544).** Everywhere a payment is recorded, the amount above the invoices gets
  the same choices: kept on a budget (a donation, a fundraiser…), applied to the customer's other open invoices
  (ticked and filled oldest due date first), kept as account credit, or refunded. A customer who still owes on
  another invoice is never given credit. Refunding now opens the **Refund** form, linked to the invoice and filled in,
  so the check number can be entered; nothing is withdrawn until it is recorded. **Record payment…** on an invoice
  opens the same form as a payment for several invoices, with the customer's other open invoices listed.
- **Customer credit (#534).** An overpayment not refunded is the customer's **account credit**. It is applied
  automatically when their next invoice is marked as sent (oldest first), shown on the invoice and its PDF (**New
  charges, Account credit applied, Total due**), on their other invoices, in Record a payment and on their statement. A
  Register User can take an applied credit back off, refund it, or move it to another budget (for example a donation)
  with a reason. Existing overpayments count as credit.
- **Apply a Register deposit to an invoice (#533).** A deposit entered in the Register can pay invoices: **Apply to
  invoice…** on an allocation lists the customer's open invoices (oldest due first) and, when saved, spreads the
  applied part over each invoice's budgets and links it - while the deposit's other allocations stay as entered (one
  check for an invoice and a fundraiser). Above the invoices, the rest stays on its budget, is kept as the customer's
  credit, or is refunded at once. **Link a deposit…** on an invoice now also takes a deposit already saved on another
  Income budget and moves it onto the invoice's budgets. Before, a deposit entered first could not reach an invoice.
- **One payment for several invoices (#523).** When one check pays several invoices, a Register User records it once:
  tick the invoices in the list (**Record payment for N invoices…**) or choose **Record a payment…** and pick the
  customer — or type an invoice number from a payment stub. The amount received fills the balances oldest due date
  first and each part can be changed; the Register gets **one deposit** that matches the bank, linked to each invoice.
  An amount above the balances is an overpayment on the invoice you choose (confirmed). Invoices of different customers
  can be paid together (a company or parent paying for several members), with a confirmation. Voiding the deposit
  re-opens every invoice it paid; unlinking on one invoice affects only that invoice.
- **Invoice reports for the board and members (#513).** Two reports made for publishing, each a PDF report and a
  presentation with charts, in **Reports → Share with the board and members**: **Sales by product & category** (by
  category, by product within each category and by Income budget, with share, collected and last year) and **Sales
  overview** (sales, sales tax, money collected and refunded by month, open and overdue amounts, discounts and
  write-offs, top customers and products). Run them for a Fiscal Year quarter or the year — compared with the same
  period last year — or for dates of your choice. Sales are invoiced amounts (after discounts, before tax) with what has
  been collected beside them. **Show customer names** can be turned off (*Customer 1, 2, …*), and a commentary is
  printed on the first page and on its own slide.

### Organization logos
- **One logo for everything (#503).** **System/About → General → Organization logos** holds the organization's logo,
  small mark and their dark-background versions. Every place that prints a logo has a **Logo** choice: the
  **Organization logo** (replace it once and every such place prints the new one), **Its own logo**, or **No logo**:
  each cover letter, the invoice PDF and the four Branding logos, and now also the **donation receipt letter**, the
  **year-end statement** (the same as the receipt, or its own choice) and **envelopes** (at the return-address corner,
  with the return address beside it). New templates start with no logo. Removing an organization logo lists the places
  that use it and asks first; they then print none. After the upgrade, Branding's logos are the organization logos and
  letters or the invoice PDF with the same file use them, so nothing prints differently.

### Reminders
- **Reminder tasks (#551).** A reminder can carry **steps** in front of its **objective** — the reminder itself, always
  the last task. Steps are marked completed one at a time in any order, with the next open one marked **Next** and
  *Marked completed by* who and when; reorder them by dragging a step by its handle (⠿) or with ↑/↓ as the routine is
  refined. Marking the objective completed
  (or **Resolve…**) finishes the reminder; with steps still open a note is needed and they show as skipped. A repeating
  reminder starts again with no task completed. Any task — the objective too — can name a contact — a fixed organization or person, or
  **whoever holds a position** (e.g. City Clerk, so a new clerk is picked up automatically) — with their email, phone
  and mailing address (the name opens a read-only view of the entity listing every field, blank ones as *—*), and can open a report or page
  (e.g. **End of Year Audit**) with one click. The Position field suggests the positions already held as you type —
  matching any part of the title or a holder's name, each listed with who holds it — like the organization or person
  field. Steps stay editable while the reminder is shown. Existing reminders become reminders with just their objective: nothing changes until
  steps are added. The **Entities** list now shows each person's **position**, and its **Search** finds entities by
  position as well as name, number or email. On the **Dashboard**, a reminder with steps starts collapsed to its title,
  due date and progress (*1 of 4 steps done*); the **▸** button (the same one as the Register's expandable
  rows) shows its steps and **▾** hides them again. A reminder without
  steps is always shown in full, and the Notifications page shows every reminder in full.

### Dashboard
- **FY Progress (#553).** A third box beside *Income budget* and *Expense budget*. It shows:
  - **The result so far:** income minus expenses, as a green **surplus** or a red **deficit**.
  - **The projected year end:** this year so far plus the middle (median) of what the previous three Fiscal Years did
    in the rest of their year. Seasonal income and a one-time event in one year are handled; without a previous year
    it uses this year's pace. It shows *not enough information yet* in the first 3 months.
  - **The budgeted result:** the income budget minus the expense budget.

  A new user-guide page, **How the budget figures are worked out**, explains every figure in the budget boxes in plain
  language, with an example. The box links to it.

### Optional modules
- **Turning a module on or off updates the menu at once (#482)** — no page reload (for the Administrator who changes
  it; other users see it at their next sign-in or reload, as before).

### Events & Fundraisers
- **Highlight boxes keep words whole (#509).** In the Fiscal Year fundraising report (and the fundraiser report and the
  Quarterly / Annual report), a long name in a highlight box such as *Top fundraiser* moves whole words to the next line
  and, only if a word still doesn't fit, uses a smaller type - "Golf Tournament" no longer prints as "Golf Tourna-ment".
  The dollar figures beside it keep their size.
- **The Fundraisers module is now Events & Fundraisers (#429).** The menu item is **Events**; the module setting and
  the pages read *Events & Fundraisers*, and the setting lists examples (fundraisers, a Summer Cookout, an annual
  picnic…). Nothing moves: every fundraiser, its buckets, reports and history stay where they were.
- **Each record is a Fundraiser or an Event.** Choose the **Type** when you create or edit it. An Event (for example
  a cookout that isn't meant to raise money) shows income, expenses and net, without the goal or donation receipts. A
  Fundraiser works as before. Every existing record is a Fundraiser after the upgrade.
- **Changing the type** keeps the goal and receipt settings (hidden while it is an Event) and is recorded in the audit
  log. A series holds one type: *Continues from* lists only the same type, and an event linked with others is taken
  out of its series before its type changes.
- **Required budgets.** Once budgets are chosen, a **Fundraiser** needs an Income and an Expense budget, and an
  **Event** an Expense budget (Income optional), in each Fiscal Year it uses. A record with no budgets yet can still be
  saved. Results can't be marked final while a required budget is missing; a record from before the upgrade that
  misses one shows a warning until it is added (or the type is changed).
- An event using two Fiscal Years shows **one Income and one Expense budget figure** (combined).
- **Reports:** the stakeholder report and presentation work for both (an Event's report says "event" and has no goal);
  the Fiscal Year fundraising report and presentation list Events in a **separate section**, not in the fundraising
  totals; the Quarterly/Annual report shows no goal for an Event.
- **One Report… button (#489).** The fundraiser page's Stakeholder report card no longer repeats the Report… button
  from the page header.
- **Presentation charts stay readable in any color scheme (#490).** Category names sit below the chart (a negative bar
  can't cover them), value labels sit on a small box in the slide's color (a line or bar behind them never touches
  the text), and a scheme color too close to the slide background is darkened or lightened in the presentation until
  it stands out (at least 3:1). Your branding settings don't change.

### Attachments
- **Identical files are stored once (#425).** When you attach a file that is already stored anywhere in PennyWarden,
  the file is not saved to disk again: the new attachment is linked to the stored copy. Nothing changes on screen —
  each record still has its own attachment, with its own name, uploader and date, and removing it never affects
  another record. PennyWarden's own saved PDFs (Close report, check record copies, receipt, statement and envelope
  copies) follow the same rule. The audit log notes when an added attachment shares a stored file.
- **Same file twice on one record asks first.** If the file you pick is already attached to the record you are
  adding it to, PennyWarden asks *Same file already attached* — **Cancel** (nothing is added; pick the file you
  meant) or **Attach anyway**. A match on a different record never asks.
- **The upgrade merges existing duplicates.** At the first start after the upgrade (after the installer's pre-upgrade
  backup), attachments with identical content are linked to one stored file and the extra copies are removed. Each
  file's checksum is verified first; a file that no longer matches its recorded checksum is left alone and reported in
  the log and the audit event. A restore of a backup from an earlier version is merged the same way.
- System/About → **Health** shows how many files are shared and the space saved.

### Register
- **Clean printout (#468).** Printing the Register with the browser's or app's Print now gives a portrait page with a
  short header — *Register — bank account* and the printed date, the filters that are applied, and the balances on one
  line — followed by the register as filtered on screen, two lines per transaction: Date, Cleared, Check #, Invoice #,
  Deposit, Withdrawal and balance, then Entity, Description and Status. Long entity names and descriptions are
  shortened with "…". The screen's filters and balance tiles, the ▸ details and the 📎 column are not printed; long
  registers repeat the column headings on each page.
- **Voids sort by their date when sorted by Cleared (#471).** A voided (or deleted) transaction that never cleared is
  final, not outstanding, so it is now placed by its transaction date instead of with the uncleared items at the top or
  bottom. Uncleared transactions that are not voided still stay together as outstanding.

### Help and the user guide
- **The user guide is a book (#473, #488).** A **Contents** page lists the chapters (Getting started, Register,
  Budgets, Invoices …); each chapter lists its pages, and each page explains one task step by step, with **pictures**
  of the screens (taken from the made-up demo organization). **Search** on every page finds pages by their words. It
  replaces the single long guide; the "what's new" notes of earlier releases are kept in `docs/archive/`.
- **Help in the app.** **Help** at the bottom of the menu opens the contents for every role, and the **?** at the top
  right opens the page about the screen you are on (on a screen your roles can't open, the contents). Each page says
  which version it applies to. The guide is part of the app, so it matches the version you have installed and works
  without an internet connection.
- **On pennywarden.org.** The **User guide** page has the same book, with an **Applies to** list on every page to
  switch to another version: the book for 2.4 and later, the single "what's new" document for 1.10 to 2.3.

### Check printing
- **Cover letter logo top right (#466).** A third logo position, **Top right, beside the letterhead**: the logo sits
  level with the organization's name at the right margin, and the letter text is not pushed down. The letterhead and
  date lines wrap short of the logo; the address starts below the logo only when the logo is taller than those lines.
- **Top right: above or beside the letterhead (#520).** Donation receipt letters and year-end statements, and payment
  cover letters, offer the same four logo positions: **Top left**, **Top center**, **Top right, above the
  letterhead** (the letter text moves down) and **Top right, beside the letterhead** (the text stays where it is).
  Letters already set to Top right keep their look: above on donation letters, beside on cover letters.

### Security
- **pydantic 2.14.2 (Dependabot #476).** Fixes two pydantic security advisories (GHSA-qpmf-fgh3-ff25: JSON input
  matching an unused alias or field name was silently dropped instead of refused; GHSA-3r8g-cqwr-jr29: extra data in
  TypedDicts and pydantic dataclasses with `extra="allow"`). PennyWarden uses neither aliases nor those types - its
  request models refuse unknown fields - so it was not affected; updated as a precaution. Also XlsxWriter 3.3.1 (used
  for the presentations' chart data) and, for the tests only, pytest 9.2.0. No change in how PennyWarden behaves.
- **opentelemetry-api 1.45.2 (CVE-2026-126360).** A crafted `traceparent` value could make the W3C trace-context
  propagator spend a very long time matching it. The package comes in with FastAPI; PennyWarden never extracts trace
  context, so it was not affected. Updated so the security check passes. No change in how PennyWarden behaves.

### Under the hood
- **Faster checks (CI).** The automatic checks on every pull request run in three jobs side by side (backend tests,
  the web build with the browser tests, the version, notices and dependency checks), the backend tests use every core
  of the build machine (pytest-xdist 3.8.0, for the tests only), and each test starts from a database migrated once
  instead of migrating its own, with cheaper password hashing for the test users only. The tests are unchanged and
  PennyWarden itself keeps its password hashing; no change in how it behaves.

## 2.3.0 — 2026-11-01
PennyWarden 2.3.0 (in progress).

**Upgrading:** two database migrations (`0090_late_proceeds`, `0091_reminder_resolution_link`), applied automatically.

### Events & Fundraisers
- **Proceeds paid later (#588).** An event run with an outside organization that pays months later — a county fair
  in August whose fair board sends the check the next April — can be marked **Proceeds paid later**, with the expected
  payer and month. Until someone marks **All proceeds received** it is **Awaiting proceeds**: listed on the Dashboard,
  shown as *Proceeds pending* in its reports, and never *Final*, even after its Fiscal Years close. The check is entered
  as a normal deposit in the year it arrives (any Income budget); saving it from the expected payer asks whether it is
  the event's proceeds, or **Add received proceeds…** links it from the event. A linked deposit counts with that event
  only, in the event's own year, and the fundraising report of the year it arrived lists it under *Proceeds received
  this year for earlier events*. Waiting never holds up closing a year.
- **Events in closed years (#588).** A Budget Manager can now set up an event dated in a Closed Fiscal Year and choose
  that year's budgets, to load past events — reporting only; nothing financial changes.

### Reminders
- **What resolved a reminder (#594).** Resolving a reminder can link the register transaction or the event that
  resolved it; the resolved reminder shows it as a link that opens it. The link can be added, changed or removed later
  by whoever can resolve the reminder, and every change is audited.

### Reports
- **A new Reports screen (#375).** Reports opens on a **catalog**: every report and presentation you can run, grouped
  by purpose — *Share with the board and members*, *Audit and year-end close*, *Analyze activity*, *Plan budgets*,
  *Fundraisers* — each with what it is for, who it is for and what it produces (PDF, PPTX, CSV). A search box filters
  by name and description, and **Recently run** shows your last 5 runs: one click opens the report with those options.
- **Each report has its own page and address** (for example `/reports/quarterly`), which can be bookmarked; Back
  works. Every page has the same header and one action row (**Open** · Download PDF · Download PPTX · Download CSV).
  A compact list with its own search box on the left switches reports without going back to the catalog.
- **Reports that lived elsewhere are here too:** the Fiscal Year fundraising report and deck, the Planning Sheet and
  the cash count sheet. The buttons on Fundraisers, a fundraiser's page and Fiscal Years stay, as shortcuts that open
  the report here with the year, fundraisers or fundraiser filled in.
- Each report fills in **your last options** (Fiscal Year, account, period…), remembered on the server so they follow
  you to another computer. Free text such as commentary or notes is not remembered.
- Reports you can't run (your role, or a module that is off) are not listed, and their address is refused.
- **Report settings (#376).** *System/About → Report settings* lets an Administrator choose how the catalog is grouped
  for the whole organization — by **Purpose** (the default), **Subject** (Fiscal Year · Budgets · Accounts/Register ·
  Entities · Fundraisers · System) or **Audience** (Board & members · Treasurer/Budget Managers · Auditors) — and
  within it add, rename, reorder and remove categories and move reports between them. Removing a category asks where
  its reports go. Each grouping keeps its own changes; *Reset to defaults* puts one back. Grouping is only for finding
  reports: who can run a report doesn't change. Changes are in the audit log.
- **Quarterly and Annual financial report (#373).** Reports → **Quarterly / Annual**: choose the Fiscal Year and Q1–Q4
  or Annual, add optional commentary, and open the PDF report or download a presentation (.pptx) for the board. Both
  show highlights (total cash, net cash change, budgets over budget, fundraiser net), every account's start and end
  balance, cash flow by month (money in, money out and net; the deck charts it), the budgets with their sub-budgets
  (the quarter and the year to date, or Q1–Q4 and the year) and the fundraisers, with last year's figures beside
  them when there is an earlier Fiscal Year.
- Everything is as of the end of the period: transactions dated later are left out. A quarter or year still under
  way can be reported, marked **Preliminary — as of** today (an Annual report for a year that isn't closed is
  Preliminary too); a period that hasn't started can't be chosen. Earlier quarters count only in the year-to-date
  figures.
- A fundraiser belongs to the quarter its event ends in. An earlier quarter's fundraiser with transactions dated in
  the chosen quarter is listed as **Revised**; activity after the cutoff is noted, not counted. Fundraisers of the
  quarter get their own page: income and expenses by budget line, seed cash, last year's result in the same series
  and the goal, when there is one.
- In the budgets' *Over / under* column, income received above its budget reads **+$X above budget**, as elsewhere in
  the app (it showed as a negative amount). An account whose opening balance is dated on the Fiscal Year's first day
  now shows that balance as its starting balance (it showed a dash).
- Generating either file is recorded in the audit log (Fiscal Year, period, cutoff, Preliminary, whether there was
  commentary). Requires the financial view permission, like the other reports.

### Budgets
- **Budget amounts are gross, and PennyWarden says so (#371).** When an expense is reimbursed, the reimbursement is
  recorded in an income budget, so the expense budget's actual is not reduced. Wherever budget amounts appear,
  PennyWarden now says this in one sentence: *Budget amounts are gross. Offsetting income or expense recorded in a
  budget of the opposite type, such as a reimbursement, is not subtracted.* It appears under the budget tables on the
  Budgets, Fiscal Year and Budget Review pages, behind an ⓘ on the Dashboard's budget tiles and the *Expense budgets:
  budgeted vs spent* chart, and as a small footnote directly under every budget table in the End of Year Audit and
  Fiscal Year Close reports, the Budget Review PDF (and its chart) and the Planning Sheet. The budget *Amount* is now
  labelled **Gross amount** in the budget form and tables. No figure changes.
- **Budget Review: budgets that are not in the chosen year (#382).** The review now also lists the budgets that had
  figures in the years shown but have no budget in the chosen Fiscal Year — a PennyWarden budget that was dropped, a
  sub-budget that was dropped from a parent that continues, and a budget from before PennyWarden that nothing
  continues. They are mixed in with the Income and Expense budgets in code order, under the line's **most recent**
  code and name, tagged **Not in FY…, last FY…**, with their years and the average of the years they had figures; the
  current-year, projection and next-year columns show —. Lines follow the continuation links, never the code, so a
  reused code is never merged with an unrelated budget. On the screen, in the PDF and the CSV (and so in the review
  appended to the Planning Sheet). A review of one budget or one parent is unchanged.
- **Budget Review PDF on one page across.** Choose the PDF paper — letter or legal, both landscape — with the other
  options. Prior years, *Projected* and *Next year's budget* can add up to 6 columns on letter and 9 on legal, so
  every column stays on the page (it used to continue the columns on the next page); the Prior years list offers only
  what fits. Prior years run 0–9 — *All linked years* is gone, and a saved "all" becomes the most that fits.
- **Estimated years before PennyWarden (#390).** A budget year entered from before PennyWarden (*Add an earlier
  year*, *Before PennyWarden*, *Correct*) has an **Estimated** box; when it is ticked a note saying why is required.
  The CSV import takes an optional *estimated* column (yes/no; an estimated row needs a note). The year is marked
  **\*** in the budget's History and the Budget Review (screen, PDF and CSV), with a footnote *\* Estimated: <the
  note>*; in the Budget Review chart its bars are lighter and its label carries the \*.
- **A year whose money was in another budget (#414).** A budget that is new on its own (for example a sub-budget
  split out of a parent) can say where its money was in earlier years. On the budget's **History**, *Add an earlier
  year* has a second choice: **Its money was included in another budget that year**. Choose the year (a Fiscal Year
  in PennyWarden, or an earlier year before PennyWarden), the budget it was included in (any budget of the same type,
  at any level) and an optional note; no amounts. The Budget Review then shows *included in 102 Fundraisers → 100-00
  Other* in that year instead of —, on the screen, in the PDF and the CSV. The year has no figures of its own, so it
  isn't counted in **Avg**; the other budget shows nothing extra. *history on parent* (2.2.0) still shows where the
  parent held one amount of its own and nothing is marked. A mark is retired with a reason, never deleted.

### Fundraisers
- **An optional goal for a fundraiser (#372).** *New/Edit fundraiser* has a **Goal (optional)** field. When a goal is
  set, the fundraiser page shows it beside the totals with the net compared against it: the percentage of the goal
  reached and how much is still to go (or how far it was exceeded). The goal is informational only — it never blocks
  anything — and changing it is recorded in the audit log like other fundraiser edits. *Create next year's* does not
  copy the goal.
- **Estimated results of earlier years (#390).** *Fundraiser series → Enter a prior year* has an **Estimated** box
  (a note saying why is then required), and an entered result now has **Correct…** (amounts, note and Estimated, with
  a reason; recorded in the audit log with before and after values). An estimated year is marked **\*** — e.g.
  *2022\** — in the stakeholder report (PDF and Word), its presentation, the Fiscal Year fundraising report and
  presentation (tables, chart labels and speaker notes), with the footnote *\* Estimated: <the note>* under the
  table, slide or chart. In the charts an estimated year's bar is also lighter; the \* and the footnote carry the
  meaning, never the color alone.

### Donations
- **Include EIN on receipts (#393).** Donations Setup → Organization has an **Include EIN on receipts** option, on by
  default (also for existing setups, so nothing changes). Off: receipts and year-end statements leave out the EIN row,
  `{ORG.EIN}` prints blank in the letter text, and Donations Setup warns if the text still uses it. On but no EIN
  entered: Donations Setup, the receipt dialog and Donation Statements say so, and printing stays blocked until the
  EIN is entered in System/About or the option is turned off. With the option off a Register User can still put
  `{ORG.EIN}` in one donor's *Details for the receipt* (for example for a non-cash gift over $500 and Form 8283): saving
  asks for a confirmation and a reason, printing asks once more, and both are in the audit log with the reason.
- The receipt dialog's "setup missing" message now points to System/About → Organization, where the EIN and address
  are entered.

### Letters that run onto a second page
- **The signature no longer ends up alone on page 2.** Donation receipts, year-end statements and payment cover
  letters that only just run over are fitted onto one page (tighter spacing, then up to 1 pt smaller type). When a
  letter really needs two pages, its last paragraph moves to page 2 with the closing and signature.
- Page 2 onward is headed with the organization, the document and its number, and *Page 2 of 2*; page 1 ends with
  *Continued on page 2*. The window-envelope layout, pre-printed letterhead and the room to sign by hand never shrink.

### Setup pages (#394)
- **One layout for every setup editor.** Donations Setup, check styles, the payment cover letter and the envelope
  editors (Payments, Donations and the Envelopes page) now put the settings on the left and the live preview on the
  right on wide screens. The preview is locked: it stays in the window while you scroll through the settings and
  watch the result (a preview taller than the window scrolls inside its column).
- On narrow screens the preview sits at the top of the page, with **Keep at the top** to lock it there (remembered
  per page while the app is open).
- Check Setup's **Feed modes** table now fits the settings column at in-between window widths (it used to run into
  the preview): the details stack and the text boxes shrink, and at the narrowest it scrolls inside its section.
- Donations Setup's preview switches between the **Receipt** and the **Year-end statement** (replacing *Show the
  statement preview*).

### Signers (#395)
- **One shared Signers page** (Administrators, next to Envelopes, when Payments or Donations is on) replaces the
  Signers section of Payments Setup and the typed signer name and title of Donations Setup. Each signer has a name,
  title, optional signature image (still encrypted and never downloadable) and *Used for* tags: Checks, Payment cover
  letters, Donation receipts and statements. Each area offers only the signers tagged for it, and a signer in use
  can't be retired or lose that tag until those settings change.
- **How the signature shows on letters.** Cover letters, donation receipts and year-end statements each choose a
  signer and one of: *None*, *Printed name and title*, *Signature image and printed name*, or *Printed name with
  space to sign by hand*. The year-end statement can use its own signer or follow the receipt. Cover letters can
  still follow the check's signer (*Same as the check*, the default).
- **The signer chosen when printing.** A receipt, year-end statement or cover letter can leave the signer to the
  Register User when printing (the one in the settings is the default). The print screen asks only when more than one
  signer is tagged for that kind of letter. A reprint starts from whoever signed the copy it reprints; *Print all*
  year-end statements uses one signer for the whole batch; a cover letter starts from the check's signer.
  An ⓘ beside **Statement signer chosen** explains it: a statement is its own letter, signed once when printed, and
  *Same as the receipt* follows the receipt letter's setup (not the signers of the donor's receipts).
- The signature image prints only on the copy you print or download; the copy kept with the payment or donation shows
  the printed name instead, as a check's record copy does. A signer without an image falls back to space to sign
  (Donations Setup warns).

### Bank accounts
- **Correct or retire a balance history entry (#391).** In a non-register account's *History*, each entry's ⋯ menu
  has **Correct…** (change the amount and/or the *as of* date) and **Retire…** (take a wrong entry out). Both need a
  reason. Nothing is deleted: a corrected entry is marked *Corrected* (its earlier value in the tooltip), a retired
  one no longer counts and is listed under *Retired entries* with the reason. The account's current balance is
  recalculated straight away, and both are in the audit log with before and after values. A wrong *as of* date — which
  used to stay the current balance for good — can now be fixed.
- **Fill in balances from before PennyWarden (#391).** Balances dated before the first Fiscal Year in PennyWarden can
  be added, corrected and retired — even before the account's opening balance date — and are marked *Entered*.
- **A Closed Fiscal Year (#391).** Budget Managers still can't change balances in a Closed Fiscal Year. A **Budget
  Admin** can add, correct or retire one there, with a reason and after confirming the change to the closed year. It
  is recorded as its own audit event, and the Fiscal Year page and its End of Year Audit / Close reports show
  **Balance changed after close** (when, who, the account, before and after, and the reason).

### Users
- **Filters and sortable columns on the Users screen (#409).** Beside the search, filter by **Roles** (pick any
  number: a user with any of them is shown), **Security domain** and **Status** (Active, Disabled, Locked). The list
  shows *n of m users* and **Clear filters** while a filter is on. The Last name, First name, Username, Display name
  and Email headings sort the list (click again to reverse), replacing the *Sort by last name* checkbox.

### System/About
- **Choose which releases the update check looks at (#379).** *System/About → Settings* now lets an Administrator
  change **Update channel**: *Follow this build* (the default, as before), *Production releases only*, *Test builds
  and production releases*, or *Off*. It is saved to `config.toml` like the other settings (the previous file kept as
  `config.toml.bak`) and **takes effect at once** — no restart; the next check runs within about a minute. It is the
  one setting that can also be changed on a **local install**. Switching a production build to test builds asks for a
  confirmation first (*test builds are pre-release and not production ready*). Set by `FM_UPDATE_CHANNEL` or the
  command line, it is shown locked. Every change is in the audit log with before and after values. PennyWarden still
  never installs updates itself.
- A test build set to *Production releases only* is now told when the production release of its own version is out.
- **Dual branding: a light and a dark theme (#386).** *System/About → Branding* now has a **Light theme** and a
  **Dark theme**, and the Administrator chooses which one each type of output uses: **PDF reports (printed)** and
  **Presentations (.pptx)** — the fundraiser deck, the Fiscal Year fundraising deck and the Quarterly / Annual deck.
  A dark presentation has dark slides in the dark palette; a dark PDF report has dark pages. Word documents always
  use the light theme.
- The dark palette is one of the ready-made palettes (each has a dark version) or generated from the same primary
  and secondary colors (Material 3 dark scheme). For **both** themes any color role or chart color can now be
  changed directly, without choosing *Custom* first; the palette then shows as *Custom*. The same guardrails apply to
  each theme: text must meet WCAG AA contrast against that theme's background (saving is refused with the reason),
  chart colors that are too similar ask for a confirmation, and charts keep their labels. *Reset to the PennyWarden
  palette* resets both palettes.
- **Logos for dark backgrounds:** tick *Use a separate logo on dark backgrounds* to add a dark-theme full logo and
  small mark (off by default: the light logos are used on dark slides too). Same rules as the other logos.
- **New installations** present in the dark theme and print in the light one. **Upgraded installations keep the light
  theme for everything** until an Administrator turns dark on.

### Under the hood
- **Faster builds (#420).** The build of develop, test and main no longer runs the whole test suite again: the pull
  request's checks already ran it, and pull requests must now be up to date with their target before they merge, so
  what lands is exactly what was tested. A release is published about 20 minutes sooner. Every package is still
  smoke-tested before it is published, and a build run by hand on a feature branch still runs the tests first.

### Upgrade
- Migration `0060` adds `fundraiser.goal_amount_cents` (empty = no goal).
- Migration `0061` adds correction and retirement columns to `bank_account_balance` (empty: nothing changes) and the
  table `fiscal_year_balance_change` (empty).
- Migration `0063` adds `donation.ein_override_reason` (empty). Include EIN on receipts lives in the donation setup
  settings and defaults to on, so no data changes.
- Migration `0062` adds `estimated` to `fundraiser_series_result` and `budget_history_entry` (off for every existing
  entry).
- Migration `0069` adds `signer_id` to `donation_receipt` and `donation_statement` (empty for receipts and
  statements printed before): who signed each one.
- Migration `0068` adds the table `budget_inclusion` (empty): the years marked as included in another budget.
- Migration `0067` adds the table `report_grouping` (empty = grouped by Purpose, as in 2.3.0's catalog).
- Migration `0066` adds `app_user.report_prefs` (empty): the Reports screen's Recently run and last options.
- Migration `0065` adds the dark theme, the theme per output type and the dark-background logos to
  `branding_settings`. Every existing organization stays light for every output type (a branding row is added for an
  organization that had none, so nothing looks different).
- Migration `0064` adds `check_signer.areas`: every existing signer is tagged for Checks. The Donations Setup signer
  name and title become a signer tagged for donation letters, signed with space to sign by hand as before. Cover
  letters keep signing with the check's signer by printed name; a typed fallback name (without variables) becomes a
  signer tagged for cover letters. Nothing prints differently.

## 2.2.1 — 2026-10-30
Security hotfix for 2.2.0. No database migration; going back to 2.2.0 is just reinstalling it.
- **pypdf 6.21.4 (seven advisories, CVE-2026-119203 to CVE-2026-119209).** A specially crafted PDF could make pypdf
  loop forever or use a very large amount of memory or time. PennyWarden opens PDFs that users attach (to include
  them in the End of Year Audit and Fiscal Year Close reports), so a signed-in user who can add attachments could
  upload such a file and slow down or stop the server when one of those reports is run. No data could be read or
  changed. pypdf 6.21.2 → 6.21.4 fixes all seven; nothing else changes.

## 2.2.0 — 2026-10-30
PennyWarden 2.2.0 (in progress).

### Security
- **Sign-in: a refused password is cleared (#343).** After a wrong username or password (or too many attempts) the
  password field is emptied and the cursor put back in it; the username is kept. The message still doesn't say which
  of the two was wrong.
- **Password requirements, ticked off as you type (#343).** *My account → Change password* shows the requirements
  beside the fields (stacked on a phone): at least 12 characters (at most 128), a letter and a digit, not the
  username, different from the current password, and the confirmation matches. Each is red until met, then green with
  a check mark; screen readers hear "met" / "not met". A refused change keeps what was typed. The same list appears
  wherever a new password is chosen (after a temporary password, *Forgot password?*, the Initialization Wizard, and
  an Administrator creating a user or resetting a password). The requirements come from the server
  (`GET /api/auth/password-policy`); the password rules themselves are unchanged.
- **Two-step verification: use your own authenticator key (#327).** Setting up two-step verification offers *Use my
  own key instead* under the generated key: the key from an authenticator entry you already have (at least 16
  Base32 characters; a note under 32) or an `otpauth://totp/` link (6 digits, 30 seconds, SHA-1 only). After a reset
  your existing authenticator entry keeps working. A current code made with the key is still required, a new set of
  recovery codes is issued, and the key never appears in logs, the audit log or error messages.
- **Reset two-step verification: *Possible compromise* (#327).** An Administrator's reset (and
  `pennywarden reset-mfa --compromised`) can be marked as a possible compromise: the user's next setup then accepts
  only a newly generated key. The audit log records the marking and whether a setup used an own key (`compromised`,
  `own_key`), never the key.
- **FastAPI 0.162.0, Starlette 1.10.0, pydantic 2.14.1 (#339).** Framework updates (Starlette's request-URL
  hardening, pydantic's validation fixes). No change in how PennyWarden behaves.
- **Other dependency updates** (from Dependabot #352 and #353): SQLAlchemy 2.1.6, Alembic 1.20.1, ReportLab 5.1.0,
  XlsxWriter 3.3.0, and the build tool Vite 6.4.5 (a security fix for its development server, which PennyWarden
  doesn't ship). Bug-fix releases; no change in how PennyWarden behaves.

### Backup and restore
- **Choose what to restore (#319).** After the backup is checked, **What to restore** lists its parts — **Data**
  (always as one unit), **Settings** (General, Backups, Payments Setup, Donations Setup, Branding, each on its own),
  **Reminders** and **Users** — all ticked. Untick what should stay as it is now, choose **Review** to see what will be
  replaced and kept, then restore. Everything ticked is the full restore as before.
  - A partial restore **keeps the current audit log** and records what was restored.
  - Users created after the backup are kept but inactivated when Users are restored without Data.
  - If the restored records refer to users who aren't here, they are listed first: add just those users from the
    backup, or restore Users too.
  - The backup's encryption key is always used; what is kept is re-encrypted with it when the backup comes from another
    installation (moving to a new host).
  - On the command line: `pennywarden restore FILE --only data,reminders` or `--skip settings,users`, and
    `pennywarden restore FILE --list` shows the parts a backup holds. See docs/backup-restore.md.

### Try the demo
- **A ready-made demo (#243).** Each release now includes `pennywarden-demo-<version>.fmbak`: a made-up band boosters
  club with this year's approved budget, a register with receipts, a fundraiser, reminders, printed checks with a
  ready-made payment cover letter, last year closed, and two years before PennyWarden entered from its "old
  spreadsheets" (one budget renamed, one renumbered, one that stopped). Restore it on the first screen of a new install (passphrase `pennywarden demo`) and sign in as
  `demo-admin`, `demo-budget`, `demo-register` or `demo-auditor` (password `Demo-PennyWarden-2026`).
  - A **DEMO** banner on every page. Nothing is kept: the demo is put back on every start and by **Reset demo data**
    (on the banner, and on the sign-in page for anyone locked out).
  - The demo runs only on the computer it's installed on (its passwords and key are published): no server mode, no
    network address.
  - **Remove the demo and start fresh** (the demo Administrator, or `pennywarden remove-demo`) removes everything of
    it — data, users, audit log and its key — and the Initialization Wizard comes next.
  - pennywarden.org has a *Try the demo* section. See docs/demo.md.

### Testing mode (server installs)
- **A test server that doesn't make you wait (#231).** `testing_mode = true` in `config.toml` (only there — never from
  the web) turns a server install into a test server: a striped **TESTING MODE** banner on every page, including the
  sign-in page, and **System/About → Testing** for Administrators, which moves timers and schedules instead of waiting:
  - the next scheduled backup (or *Run as if due now*), and *Retry the failed backup now*;
  - backup runs moved back in time, to see what retention keeps and removes;
  - the time of the last successful backup, to bring up (or clear) the backup reminder;
  - clearing the reinitialize cooldown;
  - moving an organization reminder's due date;
  - *Check for updates now*.
  The real clock is never moved, nothing financial changes, and every action is in the audit log as a testing action.
  Backups made in testing mode are marked: the app won't restore one onto a server that isn't in testing mode (the
  server owner can, with `pennywarden restore FILE --accept-testing-backup`). Local installs ignore the setting for now.

### Budgets
- **Budget history before PennyWarden (#284, #381).** Budget Managers can enter the budgeted and actual figures of
  years before the first Fiscal Year in PennyWarden, from the old spreadsheets, so a budget's history is complete:
  - **Budgets from before PennyWarden** (*Budgets → Before PennyWarden…*): each budget as it was in the old
    spreadsheets (code, name, Income or Expense) with its years, with search, Type and Continued filters, sortable
    columns and **Clear** (#411). Every financial role and Auditors can read them.
  - **Linked, never matched by code.** A budget in PennyWarden shows those years once it *continues* one of them:
    choose it under **Continues** (a *Before PennyWarden* group) or link it from either side. So a budget that ran
    in 2022 and 2023, skipped some years and comes back can show its old years again; and a code that was reused
    for a different budget stays separate (unlink it, rename it, link it to the right budget — nothing is
    re-entered).
  - **Any level.** A former budget can be continued by a budget or a sub-budget (an old flat 101 by today's 100-01),
    and by a parent's **Other** (-00), where the old spreadsheets kept the uncategorized amounts on the parent row.
    A parent without its own figure for a year shows the sum of its sub-budgets' and Other's; if both are entered
    and differ, a note says so.
  - **Each year keeps the code and name it had**, and the budget is shown under its most recent ones (2024 *104
    Raffle Fundraiser*, 2025 *104 Raffle* → *104 Raffle*). The Budget Review says *as …* where a year was called
    differently.
  - **On a budget's History** each entered year shows the code and name the budget had that year. *Add an earlier year* (creates the budget from before PennyWarden and the link the
    first time), *Link… / Change… / Unlink*. Entries can be corrected or retired (with a reason), never deleted;
    a budget from before PennyWarden can be retired too. Every change is in the audit log.
  - **From a CSV file:** *Budgets → Import earlier years…* takes *budget code, type, former code, former name, year,
    budgeted, actual, note, line*. The budget code is the budget of the chosen Fiscal Year that continues it (empty
    for one nothing continues; then the type is needed). Rows with the same budget code are one budget; without
    one, rows with the same former code are; the *line* column keeps a renumbered budget together. The template
    lists the year's budgets (with -00 for Other) and template rows left empty are skipped. A preview shows each
    budget from before PennyWarden (new or existing), the link it gets and each row (saved, duplicate or refused with
    the reason) before anything is saved.
  - **Where they show:** the budget's History and the **Budget Review** (screen, PDF and CSV — and so the review
    appended to the Planning Sheet), after the Fiscal Years in PennyWarden, labelled *Entered*. Not in the dashboard
    charts. They never change actuals, registers or Fiscal Year closure.
  - Years a Fiscal Year in PennyWarden covers are refused, so nothing is counted twice.

### Reports
- **Comparisons to a date before any data (#348).** A Financial Flow Report compared with a date before an account's
  first data now uses its **earliest available data** — the first dated balance, or the register's opening balance —
  instead of $0, so the Change column no longer shows the whole balance as growth. The review screen marks each such
  account (ⓘ, with how to give it a real balance on that date). The new report option **Show notes on substituted
  starting values** (off by default) prints a note for each one, for example "Savings: starting balance is the first
  recorded balance, 2026-07-01 (no data on 2026-01-01)."
- **Bank accounts: *Account opened* (optional, #348).** For an account opened after PennyWarden was set up: dates
  before it count as $0, the report doesn't list it before then, and dashboard balance charts start there. Blank
  means the account existed before PennyWarden. Changes are audited.
- **Budget Review: "history on parent" only where it can be true.** A sub-budget with no figures of its own in a
  year now shows *history on parent* only when the parent held one amount that year (no sub-budgets besides Other).
  Where the parent's figure is its sub-budgets' (recorded with sub-budgets, or entered as their sum), the new
  sub-budget shows "—": it had no history then. Same on screen, in the PDF and the CSV.

### Donations part 2 (#325)
- **A Donations page** (navigation, when the module is on): Register Users record donations and print receipts there;
  the other financial roles and Auditors see them.
- **A receipt before the money.** A donation can be recorded and its receipt printed before anything is deposited;
  without a received date the receipt prints *Date received* blank, to fill in by hand. **Create transaction** then
  records the deposit from the chosen donations (one allocation per donation, split further if needed), links them
  and attaches their printed receipts. Money not yet deposited shows *Awaiting deposit*.
- **Items (not money).** Listed on the receipt by description only, with a note (editable in Donations Setup, at least
  8 words; empty = the default); the receipt total covers money only. An optional estimated value for the
  organization's records (never printed), *Value not entered* until there is one or *No value will be provided* with a
  reason, and **Received** with its date. The Audit and Close reports list **Non-cash donations received** in the year.
- **One donation model** for both flows: donations marked on a deposit (2.1) are migrated into it. The register wins
  after linking; voiding a deposit created from donations unlinks them (receipts stay valid), while donations marked
  on a deposit keep void receipts as before. Cancel (with a reason) only while nothing is received. Received lines in
  a Closed Fiscal Year are locked. Audited: `DONATION_CREATED`, `DONATION_UPDATED`, `DONATION_LINKED`,
  `DONATION_UNLINKED`, `DONATION_CANCELLED`.
- **Envelopes for receipts, from one shared envelope library.** Envelope templates are now one library used by
  Payments and Donations: each template has *Used for* tags and each feature its own default. A global **Envelopes**
  page (Administrators) lists them all; Payments Setup and Donations Setup each list their own, create templates for
  themselves and add other templates to themselves. Removing a feature's tag from its default asks for another
  default; removing it from the last one hides envelope printing there. A template no feature uses stays as *Not
  used* (never deleted). Editing a shared template says *Also used for …*; **Duplicate for … only** makes a separate
  copy. Your envelope printer adjustments belong to the template, so they apply wherever it is used. Upgrading tags
  every existing envelope Payments; nothing else changes for Payments.
- **Print the donor's envelope** after a receipt (Donations page and the deposit's dialog), with the Donations
  default first, the return address on or off, *Test on plain paper* and *My envelope printer settings*. The printed
  envelope is kept with the donation and on its deposit (Create transaction carries it over). Audited:
  `DONATION_ENVELOPE_PRINTED`, `DONATION_ENVELOPE_TEST`, `ENVELOPE_TAGS_UPDATED`.
- **Window envelopes and fold marks for receipts** (Donations Setup), as on cover letters: the address on the receipt
  or on a separate address page, the organization's address in the upper window, fold marks on the front or back. A
  window receipt hides the envelope step (*Print an envelope anyway*).

### Year-end giving statements, donor report, fundraiser donations (#256)
- **Year-end giving statements** (Donations page → *Year-end statements*). One letter per donor and calendar year
  listing the donations received that year: money deposited in the register and items ticked Received (items by
  description only, no value), with the money total and the receipt's required statements. Cancelled donations,
  voided deposits and money awaiting a deposit are left out. Register Users print one donor, or **all donors** for a
  year as one PDF with an optional minimum total; the other financial roles and Auditors see them. Each statement is
  kept and numbered per year (S-2026-0001); the same content again prints a *Duplicate*, a change a *Corrected*
  statement. Envelopes as for receipts. The letter's wording is in Donations Setup (*Year-end statement letter*,
  with `{YEAR}`, `{TOTAL}`, `{STATEMENT_NO}` and `{DONATION_TABLE}`), with a preview and a test print (sample data).
  Audited: `DONATION_STATEMENT_PRINTED`, `DONATION_STATEMENTS_PRINTED_ALL`.
- **Donor report** (Donations page → *Donor report*, all financial roles and Auditors). Each donor's money by
  calendar year (up to 5 years side by side) and the total, the number of gifts, the last gift, and items with their
  internal estimated value; each donor expands to their donations. Filters: years, donor, minimum total. PDF (in the
  organization's branding) and CSV, optionally with each donation.
- **Fundraiser donation buckets.** A bucket can be marked **Donations**: in a deposit's *Donation receipt…* dialog its
  lines start ticked as a suggestion (saved only when you Save). The fundraiser lists **Donations without a receipt**
  with a link to each deposit.

### Entities: names, display name, mailing address and template variables (#315, #316, #317)
- **First and last name** replace the Primary Contact (the person of an Individual, an Organization's contact
  person). An Individual needs a first name. The upgrade splits each Primary Contact at the first space; Budget
  Managers see the split names under **Names to review** on the Entities page until each is edited or confirmed.
- **Name order per user** (My account → *Show people's names as*): *First Last* or *Last, First*, for how Individuals
  show and sort in the Entities list and the entity pickers.
- **Display name** (optional, *Display name same as Name* unticked): shown in the register, pickers, lists and
  reports; checks, envelopes, letters, receipts and statements print the **name**. **Mailing address** (optional,
  *Mailing address same as Address* unticked): letters, envelopes, receipts and statements use it — the organization
  profile has one too. "Same as" falls back when reading, so nothing is copied. Search and the duplicate warning use
  both names. **EIN** on organizations (12-3456789).
- **Entity variables by role**: `{PAYEE.*}` on checks, stubs, letters and envelopes and `{DONOR.*}` on receipts and
  statements — NAME, DISPLAY_NAME, FIRST_NAME, LAST_NAME, ADDRESS, MAILING_ADDRESS, ADDRESS1, ADDRESS2, CITY, STATE,
  ZIP, COUNTRY, PHONE, EMAIL, EIN, ENTITY_NUMBER (case doesn't matter; the older names still work). The variable list
  groups them by role.
- **Addressee block**: cover letters (Payments Setup) and receipts and statements (Donations Setup) have up to six
  addressee lines built from these variables. The default — name and mailing address — prints as before.

### System/About for everyone (#349)
- **Financial users** (Budget Managers, Budget Users, Register Users) now have **System/About**, read-only, with two
  tabs. **About**: the version — the same an Administrator sees, so it is easy to tell over the phone — and the update
  check: whether it is on, when it last ran and its result, with *What's new* (no *Check now*, no switch).
  **General**: the organization details and every optional module, enabled or disabled, which roles use it and
  whether yours does (e.g. *Payments — Register Users*).
- **Auditors** get the read-only **General** tab too.
- Only Administrators change anything there. Settings, Backups, Security, System health and Advanced stay hidden,
  and the "create backups" notice is not shown to financial users — backups are the Administrator's duty.

### Fundraiser series (#302, #351)
- **Events held more than once a year.** *Start a series…* (on *Fundraiser series*) can now **Add to an existing
  series**, and a fundraiser in no series has **Add to a series…** on its page — for example a spring and a fall
  breakfast in their first year in PennyWarden, when there is nothing earlier to continue from. Both count in the
  same year. Refused when the series already has an entered result for that year, so a year is never counted twice.
  Audited like a link change. A hint on *Fundraiser series* explains it.
- **Years in order, newest first.** Each series is one list by year — fundraisers recorded in PennyWarden and
  entered prior years mixed — with the current year on top. Click **Year** to show oldest first; the choice applies
  to every series and is remembered for you. Within a year: fundraisers (newest first), then entered results, then
  retired ones. The year over year in reports and presentations still reads oldest first.

### Organization branding (#280)
- **Your colors and logo on reports and presentations.** *System/About → Branding* (Administrators): choose a
  ready-made palette (PennyWarden — the default —, Forest, Ocean, Plum, Ember) or a custom one generated from your
  primary and secondary colors following Material 3, then adjust any color. Applies to every PDF report, the
  fundraiser report (PDF and Word) and presentation, and the Fiscal Year fundraising report and presentation: headings,
  title bands, tiles, table headers and chart colors. Checks, cover letters, receipts and envelopes are unchanged.
- **Guardrails:** text colors must meet WCAG AA contrast (the save is refused with the reason); chart colors that are
  too similar need a confirmation; charts keep their labels and legends. A live preview and *Reset to the PennyWarden
  palette*.
- **Logos:** a full logo (report headers, title slides) and an optional small mark (footers): PNG or JPEG up to 2 MB,
  re-encoded without metadata. An optional one-line footer text (up to 120 characters).
- In backups as its own restore section (`settings.branding`); kept through a reinitialize. Changes are audited
  (`BRANDING_UPDATED`, `BRANDING_LOGO_SET`, `BRANDING_LOGO_REMOVED`; logos by fingerprint only).
- The palette generator uses Google's material-color-utilities (Apache-2.0) in the browser.

### Upgrade
- Migration `0049` adds the table `budget_history_entry` (empty); `0050` the table `testing_state` (empty); `0051`
  the column `workspace.demo_mode` (off).
- Migration `0058` adds `app_user.fundraiser_series_sort` (empty = Fundraiser series newest year first).
- Migration `0059` adds the table `former_budget`, `budget_history_entry.former_budget_id`/`code`/`name` and
  `budget.continues_former_budget_id`: the years entered so far become one budget from before PennyWarden per budget
  line, continued by the earliest budget of that line, so nothing shows differently (#381).
- Migration `0048` adds two columns to `user_mfa` (`new_key_required`, `pending_own_key`; both off). No existing value
  changes. Going back to 2.1.2 needs the pre-upgrade data backup (2.1.2 does not know revisions 0048 and later).

## 2.1.2 — 2026-10-23
Hotfix for 2.1.1. No database migration; going back to 2.1.1 is just reinstalling it.
- **Register: changing a deposit's Entity now saves (#344).** Editing a deposit to pick a different Entity (for
  example moving transactions to the organization entity added in 2.1.0) saved without an error but kept the old
  Entity: the deposit's line still held the old Entity (hidden unless **Split** is on), and a deposit's Entity is
  taken from its lines. Lines that were on the deposit's Entity now follow the new one, and the edit form leaves a
  line on the deposit's Entity blank (*Default entity*). Lines deliberately set to a different Entity keep it.
  Withdrawals were not affected.
- **Register: a save that changes nothing** no longer asks for the cleared-transaction confirmation or adds an empty
  *Transaction updated* entry to the audit log.

## 2.1.1 — 2026-10-23
Hotfix for 2.1.0. No database migration; going back to 2.1.0 is just reinstalling it.
- **Code scanning: links built from a dropdown's value (CodeQL "DOM text reinterpreted as HTML", alerts #13–#15).**
  The *Open detail PDF* and *Download PDF* links in **Reports → Fundraiser detail (audit)**, and the *Open in
  register* link on **Payments**, now use the id of the fundraiser or bank account loaded from the server instead
  of the text value of the dropdown. Not exploitable before (each link starts with a fixed path and the dropdown's
  choices come from the server), and nothing changes on screen.
- **Mac app: fundraiser slide decks and Word reports now work.** In PennyWarden.app the fundraiser presentation and
  the Fiscal Year fundraising slide deck failed with an error (`FileNotFoundError … pptx/oxml/../templates/
  notesMaster.xml` in the log), and so did the Word stakeholder report: the app was missing folders that the
  slide-deck and Word libraries use to find their built-in templates. Windows, the Linux server and Docker were not
  affected. The macOS and Windows smoke tests now make a slide deck and a Word file inside the built app
  (`PennyWarden self-check-documents`), so a build with this problem is not released.
- **Register: *Letter or envelope…* on an electronic payment without templates.** When the organization has no
  active cover letter or envelope template, the button opened an empty dialog. It is now disabled, and its hover
  text says why: an Administrator can add a template under **Payments Setup → Cover letters** or **Envelopes**. (If
  the templates are removed while the dialog is open, the dialog says so instead of staying empty.)

## 2.1.0 — 2026-10-23
PennyWarden 2.1.0 is mostly about **fundraisers**:
- a stakeholder report as PDF or Word, and a slide deck with charts;
- fundraisers linked across years, with years before PennyWarden entered by hand;
- a Fiscal Year fundraising report with year-over-year comparisons;
- bucket categories, *Charge less a credit*, and a different contributor name on the reports.

Budget Managers get a **Budget Review** report and a **Fiscal Year Planning Sheet**. The register adds electronic
payments, sorting by date or cleared, and an attachments filter. Cover letters can print **fold marks**, and voucher
checks can have the check in the middle or at the bottom. A new optional **Donations module** prints donation receipt
letters from deposits, and the organization now has a **profile** (address, phone, email, EIN) of its own.

**Upgrading from 2.0.0.** The database is updated automatically (migrations `0035` to `0047`: columns and tables
added, no existing value changed). Going back to 2.0.0 needs the data snapshot the installer takes before upgrading
(docs/upgrade.md). Existing check styles, letter templates and reports work as before. Fold marks are off on existing
letters, and a fundraiser's report includes year over year only once earlier years are linked or entered. The
Donations module is off until an Administrator turns it on. Each organization gets its own entity (named like the
organization) for the new organization profile.

### Register
- **Sort by Date or Cleared.** Click the *Date* or *Cleared* heading to sort by it; click again for newest first. Each
  user's choice is remembered (in any browser). Sorted by *Cleared*, uncleared transactions come last (first when
  newest first) and the balance column shows the **bank (cleared) balance** after each cleared item — the figure on
  your bank statement. *Reset to default* goes back to Date, oldest first. (#262)
- **Attachments filter: All / Yes / Missing / Marked.** *Missing* lists exactly what the Fiscal Year documentation
  review warns about — no attachment, or "no attachment will be provided" without a reason — so a transaction such as
  bank interest marked with a reason no longer shows up. *Marked* lists everything marked "no attachment will be
  provided". Old links with *No* open *Missing*. (#258)
- **Electronic payments.** Tick *Electronic payment* on a withdrawal paid by ACH / bill pay, debit card, wire or an
  online portal, so it is clear why there is no check. An optional number is either a check number from your own
  sequence (counted in the missing-check review) or the bank's or vendor's reference (never in the check sequence).
  The register shows an *Electronic* badge and a *Payment* filter; the Audit and Close reports show *Electronic
  (method)* where the check number would be. In the Payments module an electronic payment is recorded without
  printing a check (a cover letter and envelope stay optional). (#260)
- **Reorder attachments.** *Reorder…* on a transaction's, an allocation's, a fundraiser's or a Fiscal Year's other
  documents sets the order they are shown and printed in the Audit, Close and fundraiser reports — for example
  invoice, receipt, approval email. New files go to the end; a closed Fiscal Year can't be reordered. (#259)

### Fixed
- **In-app links only ever point inside PennyWarden.** A link's address now follows the same rule as clicking it
  (a same-site path), so opening a link in a new tab can never lead to another site or a `javascript:` address.
  Found by code scanning (CodeQL alert #11); no way to exploit it was found.
- **Deleting a transaction releases its check number.** Before, a deleted transaction kept its check number, so
  the number couldn't be used again and nobody could correct it (Auditors see deleted transactions read-only). Now
  the number is free for another record, and the missing-check review lists it until it is reused or confirmed. This
  includes transactions deleted before the upgrade. The deleted record still shows the number to the Auditors.
  Deleting is refused while a check printed with the Payments module carries the number: void the transaction, or
  mark the check spoiled first. VOID records still keep their numbers. (#289)
- **Years before PennyWarden can be entered for any fundraiser.** Prior years were entered on a fundraiser series,
  but a series was only created when a fundraiser *continued from* an earlier one in PennyWarden. So an event whose
  earlier years are all in spreadsheets had nowhere to enter them. Now **Enter prior years…** on a fundraiser, and
  **Start a series…** on *Fundraiser series*, create the series when there is none. The entered years then appear in
  the year over year of the fundraiser's report and presentation and in the Fiscal Year report. (#292)
- **The Fiscal Year fundraising report (PDF) works with 6 or more years of history.** Its *Year over year by series*
  table was wider than the page from 6 years on, so the PDF failed with an internal error (the presentation was not
  affected). The table now fits the page and shows up to the last 6 years: fewer only when very large amounts would
  otherwise wrap, and the report says how many are shown. *Historical results* still lists every year. (#295)

### Payments
- **More voucher check layouts.** The check can be at the top, in the middle or at the bottom of the sheet, with an
  invoice stub and an office stub or one tall invoice stub. There are five new presets from the published layouts of
  common voucher stock, and *Check position*, *Stubs* and *Check top* on the setup screen. The stubs are called
  *Invoice stub* and *Office stub*. Existing voucher styles print as before. (#246)
- **Fold marks on cover letters.** A letter template can print small, barely visible ticks at the page edges where the
  letter folds in even thirds for a #10 envelope. They go on the front, or on the back of the first sheet for
  two-sided printers. Their length, distance from the edge, weight and shade can be tuned. Each user can set their
  own default, and the print screen can change it for one letter. New window-envelope letters have them on; existing
  letters print as before. (#247)

### Organization profile (new)
- **The organization's own details in one place.** *System/About → General → Organization* now holds the
  organization's address, phone, email and EIN beside its name (Administrators). The phone is formatted like an
  entity's, and the EIN can be typed as 9 digits (the dash is added). Letters, envelopes, check memos and
  stubs, and donation receipts can use them as `{ORG.NAME}`, `{ORG.ADDRESS}` (several lines, in letters, envelopes and
  receipts), `{ORG.ADDRESS1}`, `{ORG.ADDRESS2}`, `{ORG.CITY}`, `{ORG.STATE}`, `{ORG.ZIP}`, `{ORG.COUNTRY}`,
  `{ORG.PHONE}`, `{ORG.EMAIL}` and `{ORG.EIN}` (any capitalization). `{ORG}` still works. Test prints keep using a
  sample organization.
- **The organization is an entity.** It appears in Entities with a *Your organization* badge and can be chosen
  wherever an entity is chosen, e.g. for cash collected at an event, so you no longer need to create an entity for
  your own organization. It is changed only in System/About and can't be inactivated. If you created one by hand, you
  can keep using it or inactivate it. (#314)

### Donations module (optional, new)
- **Donation receipt letters** (part 1 of the Donations module; the year-end giving statement and the donor report
  follow in 2.2). An Administrator turns the module on in *System/About*, enters the organization's **EIN** and
  address in the organization profile, and, in **Donations Setup**, the receipt letter's wording (with `{VARIABLES}` such as
  `{DONOR_NAME}` and `{AMOUNT}`) and the signer's name and title, with a live preview and a test print with sample
  data only. In the register, **Donation receipt…** on a deposit marks its lines as donations (with an optional
  purpose and any goods or services given in exchange) and prints **one receipt per donor**, numbered
  *R-2026-0001*. Every receipt prints the organization's name and EIN, the donor, the amount, the date received, the
  receipt number and the goods or services statement (*"No goods or services were provided in exchange for this
  contribution."* by default); confirm the wording with your own tax advisor. Printing the same receipt again gives a
  **DUPLICATE** with the same number; after a change (amount, donor, date, purpose or goods) it gives a **CORRECTED**
  receipt with a new number that replaces the earlier one. A voided deposit's receipts show as void and can't be
  reprinted. Printed receipts are attached to the deposit. Register Users mark and print; Budget Managers, Budget
  Users and Auditors see the donations and receipts; Administrators never see deposits. Works with the Payments
  module on or off. (#312)
- **Date received and a write-up per donation.** Each donation line has a *Date received* (the deposit's date unless
  changed; it can't be after the deposit), and the receipt prints the date(s) the donor gave. Put `{DETAILS}` in the
  receipt letter and the *Donation receipt* dialog offers a **Details** box per donor, for example how the gift will
  be used; it can use the receipt's variables such as `{AMOUNT}`, and when it's left empty its paragraph is left out.
  New receipt letters include `{DETAILS}`.
- **Preview before printing, and a top-to-bottom dialog.** **Preview** shows the receipt exactly as it would print,
  from what is on the screen, marked *PREVIEW – NOT A RECEIPT*. Nothing is saved, attached or numbered, so mistakes
  are fixed before the first real receipt instead of with a corrected one. Ticking a line shows the donor's block
  (amount, dates, Details) at once; **Save**, **Preview** and **Print** are at the bottom, and Print saves first. With
  several donors, each donor's block has its own Preview and Print. Printed receipts are listed at the top.

### Budget planning (Budget Managers)
- **Budget Review** (Reports → Budget Review). Every budget of a Fiscal Year with its history over earlier years,
  following the budget continuation links, so a renumbered budget stays on one line. Each budget is a block: its
  name, then **Budgeted**, **Actual** and **Difference** rows (the difference in dollars and percent, marked *over* or
  *under*), with the years across and an **Avg** column (the average of the earlier years shown). Choose how many
  earlier years to show (or all). The current year shows the actual **year-to-date**, dated. Named *Budget Prep* in
  the first test builds (#283). Optional columns:
  - **Projected** — the average monthly activity so far carried to the Fiscal Year end. Untick a budget known to be
    complete (a finished fundraiser, say); it then shows *Complete: no projection*. Budgets of fundraisers that have
    ended start unticked, and your choices are remembered for the year.
  - **Next year** — the next Fiscal Year's budget that continues each one, with the change.

  It can be limited to one parent budget or one budget (with a chart of budgeted and actual per year). On screen, as a
  landscape PDF, or CSV. (#257)
- **Fiscal Year Planning Sheet** (Fiscal Years page → *Planning sheet…*, before or after next year is created). A
  portrait form for the budget meeting:
  - this year's Income and Expense budgets with the previous budgeted amount, the actual year-to-date and the
    projection, and a blank *Proposed Budget* column;
  - blank rows, and a second page of blank tables, for new budgets;
  - lines for the new Fiscal Year, the attendees and the meeting date.

  When a Draft next Fiscal Year exists, the sheet plans it: its name and dates are filled in, the draft amounts
  appear as *Proposed* on the row of the budget they continue (or that has the same code), with a blank *Proposed
  Revision* column; new draft budgets are listed, and budgets not carried into the draft are marked *not in draft*.
  A table that would start low on a page (in its bottom 35%) starts on the next page. The scanned sheet can be
  attached to the new Fiscal Year; it is not a required document. **Include the Budget Review** adds the review's
  pages after the sheet, in the same PDF. (#261, #286, #283)

### Fundraisers
- **Stakeholder report.** *Report…* on a fundraiser's page now produces a clean **Financial & Proceeds Statement** for
  the committee and stakeholders, as a **PDF or an editable Word document**:
  - three headline figures (net revenue, expenses, net proceeds with the net margin) and a financial summary from
    gross deposits to net proceeds;
  - revenue and expense breakdowns by category and bucket, with *Other (not in a bucket)* so they add up, itemized
    revenue, charge-less-credit detail and a net-by-category table;
  - key takeaways worked out from the figures and optional summary notes.

  Options: summary only (no itemized revenue), hide contributor names ("Contributor 1, 2…") for reports that go
  outside the organization, and a plain line list for a fundraiser without buckets. A section heading never sits
  alone at the bottom of a page; long itemized lists run on across pages in two columns. It has no transaction numbers,
  accounts, budgets or attachments. Budget Managers can write the **summary notes** and **Mark results final**; the
  report reads *Interim*, *Post-event*, *Final* or *Cancelled*. The previous detailed report (lines, excluded lines,
  documents and attachments) is now **Reports → Fundraiser detail (audit)**. (#275)
- **Fundraiser presentation.** *Presentation* in the same dialog gives the report as a 16:9 slide deck (`.pptx`)
  that opens in PowerPoint, Google Slides and Keynote. It has highlights, a revenue-to-proceeds column chart, revenue
  by category (doughnut), category detail, net by category, revenue over time, top contributors, expenses with
  charge-less-credit detail, key takeaways and summary notes. The charts are native and editable, with amounts on
  them (whole-dollar axes with round steps, so labels don't run into each other), and every slide's speaker notes give
  the exact figures and how they are worked out. Slides with nothing to
  show are left out; with contributor names off, no name appears anywhere in the file. (#276)
- **Fundraisers across years.** *Continues from (previous fundraiser)* on the fundraiser form links it with the same
  event in an earlier year — a skipped year still links — and *Create next year's…* on a fundraiser pre-fills next
  year's: the name with the year moved on, description, filter, the continuing budgets, the buckets and categories
  (without amounts) and the link, all editable. **Fundraiser series** (Budget Managers) lists each event across years:
  rename it, group it as *Other* in the charts, enter results of years before PennyWarden (*Entered*; retired, never
  deleted) and merge two series started separately. The link can be changed even in a closed year. (#277)
- **Fiscal Year fundraising report and presentation.** On *Fundraisers*, tick the fundraisers of a Fiscal Year (all
  of that year's, cancelled ones unticked, by default) and choose *Fiscal Year report…*. It covers:
  - this year by fundraiser, with net revenue, expenses, net proceeds, margin and share;
  - growth versus last year and the first year shown, the top fundraiser, the cumulative total and the peak year;
  - the annual trend (with an optional *targeted* estimate for events still to come), share by series (small ones
    as *Other*), the average per active year, and the history marked *Recorded* or *Entered*.

  Notes are remembered per year. Available as a PDF and a `.pptx` deck with charts and speaker notes. No contributor
  names. (#277)
- **Year over year.** When earlier years are known (linked fundraisers or entered results), the fundraiser's report
  and presentation add a *Year over year* section: each year's net revenue, expenses, net proceeds and margin, and
  the change on the year before. The Fiscal Year report and deck add *Year over year by series*, with a line per
  event and the change on the year before, to help decide which fundraisers to keep offering. (#277)
  To report on this year's fundraiser only, untick **Include year over year** in the fundraiser's *Report…* dialog.
  It applies to the PDF, the Word file and the presentation. (#300)
- **Different contributor on reports, also outside buckets.** *Manage line* can now show a different contributor for
  the part of a line in no bucket, or for the whole line when the fundraiser has no buckets. It is shown under *Other
  (not in a bucket)* and in the plain line list, like the per-bucket override (e.g. "Cash"). (#303)
- **Bucket categories.** Group a fundraiser's buckets under optional categories (for example *Sponsorships*,
  *Registrations*, *Day-of event*), one category per bucket or none. The Buckets table shows each category with its
  buckets beneath and a subtotal of income, expenses and net, and so does the fundraiser section of the Audit and
  Close reports. Deleting a category leaves its buckets uncategorized; no figure changes. A bucket can still hold both
  income and expenses (*Food Sales* with its sales and its supplies). (#278)
- **Contributor shown on the reports.** When assigning part of a line to a bucket, *Different contributor on
  reports* replaces the line's Entity on the fundraiser reports and presentations. Use it for lump cash the
  organization collected ("Cash", so it doesn't look as if the organization gave to itself), for the name people
  know a business by, or when someone handed in money collected from others. It is set per bucket part and recorded
  in the audit log. (#278)
- **Reorder categories and buckets** with *Reorder…*. The order is used on the page and in the reports. Existing
  buckets keep their alphabetical order until reordered; new ones go to the end. Categories and order are presentation
  only, so they can be changed in a closed Fiscal Year too. (#278)
- **Charge less a credit.** When assigning part of a line to a bucket, tick *Charge less a credit* to record the full
  charge, the amount taken off and why — a $1,500 venue invoice less a $500 pre-paid team credit, or a $200 sponsorship
  less a $6 card fee. The net (charge − less) is what counts, so every total still matches the register; the charge
  and the credit show as detail on the line and in the reports. A fully credited item (net $0) is allowed. (#278)

### For whoever runs the server
- **Scheduled backups show why each backup is kept.** The *Recent backups* table has a **Kept as** column (*Daily*,
  *Weekly*, *Monthly*, *Latest*, *Removed*), worked out with the same rules that delete old backups, so it's easy to
  check the keep settings do what you expect. (#233)
- **Backup and restore guide:** restoring with `--data-dir`, which backups the server key can restore, running a
  scheduled restore from the command line, `--list`, and undoing a restore from `pre-restore/`. (#265)
- **`sudo pennywarden apply-config`** applies `config.toml` on a Linux server without running the whole installer:
  after changing `backup_folders` (or another setting), it checks the file first and changes nothing if there is a
  problem, lets the service write to the listed backup folders, restarts the service and waits until it answers —
  putting the previous settings back if it doesn't. `--dry-run` shows what it would do. Recorded in the audit log. The
  installer uses the same command, and now checks `config.toml` before it stops anything. (#237)
- **The Linux installer follows the Bind Address.** With `host = "0.0.0.0"` (tunnel or proxy on another machine) its
  last lines list the server's network addresses to point the tunnel at; with one specific address the install no
  longer fails its health check. (#236)
### Behind the scenes
- **Release dates are set by the pipeline.** The release is dated when it is published (GitHub, pennywarden.org,
  *What's new*); `CHANGELOG.md` gets the date with the next version's first change. No extra round before each
  release. README links to the latest release instead of naming a version. (#240)
- **Test builds are cleaned up automatically.** Each test build keeps the newest 3 of its version, and the production
  release removes all of that version's test builds (release and tag). Production releases are never touched. (#329)
- **New dependencies:** `python-docx` (MIT, with `lxml`, BSD) writes the Word version of the fundraiser report (#275); `python-pptx` (MIT) and `XlsxWriter` (BSD) write the presentation and its chart data (#276). All are in THIRD-PARTY-NOTICES and every package.
- **Test data for test servers.** A manual workflow, *Build test data*, builds an encrypted backup of a made-up
  organization and keeps it as a workflow artifact for 7 days. It is never published. The data covers several years:
  closed, current and Draft Fiscal Years, printed checks, electronic payments, and fundraiser series with years
  before PennyWarden. Restore it on a test server. The sign-in password and the backup passphrase come from
  repository secrets only. See `docs/test-data.md`. (#272)
- **Security updates:** Pillow 13.0.0 (eight advisories against 12.3.0) and pypdf 6.21.2 (CVE-2026-113786, and
  CVE-2026-115572, CVE-2026-115580 and CVE-2026-115585: crafted PDFs that take a very long time to read).
- **Python dependencies are compiled with pip-tools** (`backend/requirements.in` → `requirements.txt`, same versions as
  2.0.0), so automatic dependency updates move related packages together. (#226)

## 2.0.0 — 2026-10-15
PennyWarden 2.0.0 adds the optional **Payments module** — print checks, cover letters and envelopes from the
register — and a large set of tools for whoever runs the server: a tidier System/About in tabs, maintenance mode,
server-side restore and reinitialize, a security overview, a readable and exportable audit log, and an installer for
Windows servers.

**Upgrading from 1.10.0.** The database is updated automatically (migrations `0025` to `0034`: columns and tables
added, no existing data changed). Going back to 1.10.0 needs the data snapshot the installer takes before upgrading
(docs/upgrade.md). After the upgrade, the first Administrator to sign in is asked for the first and last name of every
account. On a Linux server, run the installer as usual: it now also adds the `pennywarden` command and lets the service
write to your scheduled-backup folders.

### Payments module (optional)
- **Turn it on** in System/About → General → Optional modules. Administrators set it up in **Payments Setup**;
  Register Users get **Payments** in the menu and **Create payment…** on withdrawals in the register. Budget Managers have no access
  (docs/check-printing.md). (#60)
- **Prints on blank check stock that already carries the bank numbers:** the date, payee, the amount in numbers and
  in words (bank style, with a protective fill), the memo and the signature — never the check number or the bank
  numbers. Built-in fonts only, embedded in every PDF; text that doesn't fit is shrunk or must be shortened by you,
  never cut off silently. (#157)
- **Check styles** are made from a preset and fine-tuned with a live preview drawn to scale: **3 per page – standard
  laser** (print the top check, tear it off, feed the last one like an envelope) and **Voucher – check on top, two
  stubs** (a vendor stub and an office stub with the payment's lines and the check number). Every field's position can
  be moved; nothing can be placed in the bank-number zone. Each bank account remembers its style. (#156, #167)
- **Signers and signatures.** Signature images are stored encrypted, can't be downloaded, print only on real checks
  (and the Administrator's test prints), and every use is audited. A style can have **two signature lines**, and
  amounts above which one or both signatures are left off for a hand signature. (#159, #167)
- **Memo patterns** with `{VARIABLES}` from the transaction, with autocomplete after `{`; an Administrator sets the
  default and users can change it for one print. (#160)
- **Payments.** **New payment** enters a bill once — pay from, check date, payee (or a new vendor), one line per
  invoice with its budget, invoice number and date, description, amount and documents — shows the check amount in
  words as it will print, and records it in the register. **Create payment…** on an existing withdrawal does the same
  from the register. The Payments page lists the checks printed from each account. (#164)
- **Printing a check.** You type the number printed on the loaded check before every print. **Reprint** needs a
  reason; **Mark spoiled** records the number as a $0.00 VOID record and moves the payment to the next check. A record
  copy (marked COPY – NOT NEGOTIABLE, never with the signature image) is attached to the transaction. For a check
  written by hand, **I'm writing the check by hand** records its number (typed twice) without printing. In the
  register a withdrawal shows **Create payment…**, and once its check is printed **Reprint check or letter…**, where
  the check, or only a damaged letter or envelope, can be printed again. (#161, #165, #230)
- **Works without printer setup:** Letter pages by default, instructions for your browser, a plain-paper test of the
  actual check, and a printer setup assistant that saves each user's own small adjustment without changing the
  Administrator's layout. Test prints say TEST – NOT A CHECK and carry a 5-inch line to check the print scale. (#158,
  #162, #183)
- **Safari:** it can't show a PDF inside the page, so the print screens show a picture of the check, letter or
  envelope instead, and **Print…** opens the PDF in a new tab to print it there. (#230)
- **Cover letters** list the invoices paid and print with the check (or on their own): letterhead lines or a **logo**,
  or **pre-printed letterhead paper**; subject, greeting, an invoice table with the columns you choose and a total,
  closing; signed by name by the check's signer. Keep **as many letters as you need** (for invoices, a refund, a
  donation …); the letter is chosen for each payment. A letter can carry the addresses for a **#10 double-window
  envelope**, on the letter itself or on an address page, with a test print that shows the windows and folds.
  (#165, #176, #177, #217)
- **#10 envelopes** with the payee's address from the entity, an optional return address, and the manual feed set up
  for your printer. Printed letters and envelopes are attached to the transaction. (#166)
- **Payments Setup.** Every editor shows a live preview of what prints, with sample data, as you type — a picture of
  the printed page, so it works in every browser. New letters, envelopes and copies (**Duplicate**) are drafts until
  you save them; going back without saving keeps nothing. Sections can be collapsed and the preview kept at the top.
  (#174, #186, #217)
- **Invoice date.** Each line of a withdrawal can have an invoice date; it can be used in memos, letters and voucher
  stubs.

### System/About and running the server
- **System/About is in tabs** — About, General, Settings, Backups, Security, System health and Advanced — each with its
  own address you can bookmark. Auditors see About, Settings and Security. (#216)
- **Settings.** Every setting in effect and where it comes from. On a server an Administrator can change the proxy,
  cookie, HSTS, session, sign-in lock and log settings there (saved to `config.toml`, the old file kept; in effect
  after a restart; every change audited). (#126)
- **Rename the organization** (General). New reports, letters and backups use the new name. (#126)
- **Signed-in sessions** (Security): who is signed in, since when and from where; an Administrator can end one
  session, all of a user's, or everyone else's. (#127)
- **Security overview** (Security): HTTPS, two-step verification by role, the last backup, locked accounts and the
  security settings at a glance, with what needs attention and what to do about it. It only reports. (#131)
- **System health:** database and attachment sizes, free disk space, a database integrity check, and **Download
  diagnostics** for support (passwords, keys, amounts, account numbers and email addresses left out). Administrators
  see a warning on every page when disk space runs low. (#128, #129)
- **Maintenance mode** (Advanced): with a message, now or at a set time. Everyone can sign in and look things up —
  including reports and exports — but only Administrators can change anything; the others see the screens without
  any change actions. The message shows on the sign-in page and at the top of every page. (#130)
- **Reinitialize** (Advanced): start again with no financial data but the same users, roles and settings — after a
  checked safety backup that the server's owner can always restore. Confirmed with the word reinitialize, your
  password and two-step code; everyone sees a notice until an Administrator acknowledges it. (#125)

### Backup and restore
- **Backups the server can recover.** **Let this server recover the passphrase** (on by default) lets the server's
  owner restore that exact backup even if its passphrase is forgotten — only from the server's command line; restoring
  from the web always asks for the passphrase. (#124)
- **Restore from the command line:** `sudo pennywarden restore FILE` (passphrase prompt, passphrase file or
  `--use-server-key`); it stops and restarts the service when you say so and works on a new, empty installation.
  `sudo pennywarden restore --list` lists the backups the server can recover, with their full paths. (#124)
- **Re-entry report.** Every restore lists what was entered or changed after the backup, so it can be entered again;
  financial roles download it under Reports. (#124)
- **Backup reminder:** Administrators are warned when no backup has been made for 7 days (adjustable; 0 turns it
  off). (#126)

### Users and the audit log
- **First and last names** for every account, shown in the Users list (which gains search and sort by last name) and
  in the audit log as First Last - username. (#134)
- **Readable audit log.** Each entry reads as a sentence — who did what to which record — with the time in your time
  zone; **Details** shows what changed in plain words (amounts as currency, readable field names, transaction lines as
  a table). Administrators still see no financial content. (#133)
- **Export the audit log** for an audit review: **Export CSV** and **Printable PDF** hold every entry matching the
  filters, in the same plain words as the screen. Each export is itself recorded. (#188)

### Easier to use
- **Forms line up:** labels and inputs align on every form, text boxes, dropdowns, date fields and buttons are the
  same height, and small buttons and checkboxes sit centred on the input line. (#214)
- **Row actions in a menu:** tables show **Edit** and a **⋯** menu with the row's other actions, which works with
  the keyboard and screen readers; destructive actions come last and still ask to confirm. (#215)
- **Build time in your time zone** on My account and System/About. (#185)

### Installing on a server
- **Windows server installer:** `install-windows-server.ps1`, attached to every release, installs or upgrades
  PennyWarden as a Windows service under its own account, with HTTPS through Caddy (`-Domain`) or behind a Cloudflare
  Tunnel; every download is checked; an upgrade copies the data first and rolls back if the new version doesn't
  start. The Windows server guide (docs/install-windows-server.md) covers everything step by step. (#187, #136)
- **Linux server:** the installer adds the `pennywarden` command (`sudo pennywarden restore …`, `reinitialize`,
  `reset-password`, `reset-mfa`). New installs' `config.toml` has an empty `backup_folders = []` list with an example.
- **Test builds' release notes** start with the install command and downloads. (#207)

### Fixes
- **Scheduled backups to a folder on a Linux server** failed the folder test with a permission error even when the
  folder's permissions were right: the service is sandboxed and could write only to its data folder. The installer
  now lets it write to the folders in `backup_folders` (run the installer again after changing that list; folders
  under `/home` can't be used).
- In server mode, a scheduled backup's folder is always one of the server's configured `backup_folders`. (#168)
- Long pages no longer keep scrolling past their end.

### Under the hood
- New dependency **pypdfium2** (BSD-3-Clause / Apache-2.0), which draws the Payments Setup previews. Updated:
  FastAPI 0.143.0, Pydantic 2.14.0, SQLAlchemy 2.1.4, pypdf 6.20.0 and others (THIRD-PARTY-NOTICES.txt).
- Dependabot no longer proposes pydantic updates on their own (it can't update the matching pydantic-core with it);
  both are updated together by hand.
- UI standards for every new screen are written down in docs/ui-standards.md.

## 1.10.0 — 2026-10-09
Database migration `0024` (one table added; no existing data changes). Rolling back to 1.9.0 needs the data snapshot
the installer takes before the upgrade (docs/upgrade.md).
- **Server on Windows, documented.** A step-by-step guide for running PennyWarden for several people on a Windows
  machine — the portable zip in server mode, a fixed data folder, HTTPS through Cloudflare Tunnel or Caddy, and Task
  Scheduler to start it with Windows (docs/install-windows-server.md, #144); linked from the README and pennywarden.org.
- **Update notification (#58).** When a newer version is out, a gold circle with an up arrow appears next to your
  name in the top bar. It opens **What's new**: the release notes of every newer release, newest first, and a button
  to the download page. On a server, Administrators also see a banner above every page; on a local install the banner
  is on My account. PennyWarden itself (not your browser) asks pennywarden.org about once a day; nothing about your
  organization is sent, and an Administrator can turn the check off in System/About. Production installs are told
  about releases only; test builds also about newer test builds.
- **pennywarden.org (#83).** A product page on GitHub Pages at <https://pennywarden.org>: what PennyWarden is, for
  whom, screenshots, and direct download buttons for Windows, Mac and Linux (the visitor's own system highlighted)
  with the current version, its date and the checksums, plus help with the "unverified app" warnings. It is rebuilt
  after every release from the GitHub releases, together with the release data files the update notification reads
  (docs/product-site.md).
- **Fix: typing in the "Exclude this line" dialog of the Financial Flow Report (#139).** The reason box lost the focus
  after every letter, so a reason could hardly be entered. Dialogs now take the focus once, when they open.

## 1.9.0 — 2026-10-09
Database migration `0023` (two tables added; no existing data changes). Rolling back to 1.8.0 needs the data
snapshot the installer takes before the upgrade (docs/upgrade.md).
- **Scheduled automatic backups (#62).** System/About → Backup / Restore → **Scheduled**: an Administrator chooses
  Daily or Weekly and a time, one folder (on a server, one of the folders the server owner lists as
  `backup_folders` in `config.toml`; locally, any folder), a backup passphrase, and how many daily, weekly and monthly
  backups to keep. Backups are written without anyone signed in, encrypted with a key pair so the application can
  lock them but only the passphrase opens them; they restore through the normal Restore tab. A failed backup is
  retried after 1, 2, 4 … hours (at most 24) and Administrators see a banner until one succeeds; a backup missed
  while PennyWarden was off runs at the next start. **Test**, **Run now** and a history of recent runs; everything is
  in the audit log. Old backups are deleted by the keep rules — only files PennyWarden wrote. The download backup is
  unchanged (docs/backup-restore.md).
- **One person can run a local install (#54).** On a local install (Windows, Mac, or Linux local mode) the first
  user now holds every role: Administrator, Budget Manager, Budget Admin, Register User, Register Admin and Auditor
  (security domain *COMBINED*), so one account can manage users, keep the books and read the audit log. On a local
  install the Users page offers the roles of all three domains together for any user, and an Administrator can
  change their own roles — on an existing local install, edit your own user to add the roles you need. Servers are
  unchanged: one security domain per user, and Administrators cannot change their own roles. A user with combined
  roles whose data is later run as a server keeps them and can still be edited, but changing the roles there needs
  one domain; the Users page marks such users.

## 1.8.0 — 2026-10-09
Database migrations `0021` and `0022` (columns and tables added; no existing data changes). Rolling back to 1.7.3
needs the data snapshot the installer takes before the upgrade (docs/upgrade.md). **Every user chooses three
security questions at the next sign-in.**
- **Forgot password (#113).** Each user chooses three security questions from a list (at the first sign-in; existing
  users at their next one) and can change them in **My account**. **Forgot password?** on the sign-in page asks one
  of them at random; on a server — and on a local install with two-step verification — an authenticator or recovery
  code is needed as well. Then the user sets a new password and is signed out everywhere. The page never reveals
  whether a username exists. The user is told about the reset at the next sign-in and Administrators see a notice.
  Administrators can *Reset security questions* on the Users page.
- **Failed attempts lock the account (#113).** Wrong passwords and wrong *Forgot password* answers now add up per
  account and are kept across restarts: 5 in a row lock the account for 15 minutes, 10 for an hour (Administrators
  get a notice), 15 for 24 hours, and at 20 the account is disabled until an Administrator enables it again. The
  numbers can be changed in `config.toml` (docs/configuration.md). The user is told at the next sign-in.
- **Dependabot's Python updates run the tests (#98).** On Dependabot pull requests and develop builds, an
  out-of-date `THIRD-PARTY-NOTICES.txt` is regenerated for the run and reported (warning and run summary) instead of
  stopping the tests; a new package that is not pinned in `backend/requirements.txt` is named. Pull requests into
  test and main and their builds stay strict, and now also fail when a shipped package is not pinned
  (docs/branching.md).
- **Host command `reset-password` (#113)** for the only Administrator who forgot both the password and the answers:
  it prints a temporary password that must be changed at the next sign-in. `reset-password` and `reset-mfa` also
  enable a disabled account again.
- **Financial Flow Report (#106).** A new report on the Reports page for the treasurer's periodic update: the money
  that came in and went out of the chosen accounts between a From Date and a Through Date (empty: "Current"), one
  section per account with its income, expenses, totals and the **Difference** (green with + or red with −), and an
  overall summary when several accounts are chosen. Expenses are one line per withdrawal, income one line per part of
  a deposit; transfers between accounts and VOID transactions are not listed, uncleared ones are. Before the PDF is
  made you **review the lines**: uncheck a line to leave it out (a reason is required; it goes to the audit log, never
  onto the report) and type a note on a line to print it with the line. Optionally the report lists the Current
  balance of every account on the Through Date in Checking, Savings and Investments with Total Assets, and with a
  Compare Date the balance then and the change. Producing the report is recorded in the audit log.
- **Budgets linked across Fiscal Years (#89).** A budget can record which budget of an earlier Fiscal Year it
  continues, even when its ID or name changed, in a new **Continues** list in the budget's create and edit dialogs
  (grouped by Fiscal Year, e.g. `FY2027 - 1000 - Operations`). The link is one to one, between budgets of the same
  type (Income or Expense) and level (budget or sub-budget); Budget 0 and Other are never linked. Budgets copied into
  a new Fiscal Year are linked to their source automatically; budgets created before 1.8.0 are not linked until you
  choose. Budgets with a link have a **History** link on the Budgets page that shows every year of the budget with its
  ID, name, amount and actual. Changing the link follows the usual budget rules (unlock a locked budget first; not
  in a Closed Fiscal Year) and is recorded in the audit log.
- **Configuration documentation for the Mac (#112).** docs/configuration.md now covers the Mac like Windows and
  Linux: the data folder (`~/Library/Application Support/PennyWarden`) and how to open it in Finder, the log file,
  `config.toml` (environment variables do not reach an app opened from Finder), and starting the app with options
  from Terminal. The paragraph on earlier folder names now covers both renames (1.6.6 and 1.7.0) on all three
  systems. install-macos.md and deployment.md link to it.

## 1.7.3 — 2026-10-08
Database migrations `0019` (two roles and three columns added) and `0020` (balance history, rebuilt from the audit
log); no existing balance changes. Rolling back to 1.7.2 needs the data snapshot the installer takes before the
upgrade (docs/upgrade.md).
- **Register: filter by budget (#104).** A new **Budget** filter in the Register shows only the transactions with
  an allocation to that budget; a parent budget includes its sub-budgets. A split transaction is shown with the
  budget's share, e.g. "$40.00 of $100.00", so the amounts listed add up to the budget's activity. The choices follow
  the Fiscal Year filter (with "All dates": every year's budgets, labelled `FY2026 - 1000 - Operations`). Changing the
  bank account keeps the filter; **Clear** removes it. The Balance column and the balance tiles are not affected.
- **Budgets page: each budget opens its transactions (#105).** A budget's code and name are a link to the Register,
  on the default account (Primary, or the first in the set order), with the Budget filter set to it and the Fiscal
  Year filter set to the budget's year — also for a prior year chosen on the Budgets page. Budget 0 has no link.
- **Budget Admin: delete a budget before the Fiscal Year is approved (#52).** A new Financial role, *Budget Admin*,
  given only together with *Budget Manager*. In a Fiscal Year that is not approved yet, the budget's edit dialog has
  a red **Delete budget…** button; a reason is required. The budget gets the status *Deleted*: it disappears from
  the Budgets page, every budget list, the totals and the next year's copy, and its code can be used again. Nothing
  is removed from the database — Auditors still see it, marked *Deleted* with the reason, and the audit log records
  it. Not possible while Register transactions are allocated to it, while it has sub-budgets (delete those first),
  for Budget 0 and the system Other budgets, or when a fundraiser uses it.
- **Register Admin: delete an uncleared transaction (#53).** A new Financial role, *Register Admin*, given only
  together with *Register User*. The transaction's edit dialog has a red **Delete transaction…** button; a reason is
  required. Only an active, **uncleared** transaction can be deleted: one with a Clear/Post Date has posted at the
  bank and is final (remove the clear date first if it was put on the wrong line). VOID records and transactions of a
  Closed Fiscal Year cannot be deleted; a transfer is deleted with both legs. The transaction gets the status
  *Deleted*: it disappears from the Register, every balance, budget, chart and report. Its check number stays used.
  Auditors still see it (Register → Status → *Deleted*), with the reason and its attachments; the audit log records
  it.
- **Balance history for accounts without a register (#88).** Every **Update balance** on an investment, CD or other
  non-register account is now kept as a dated entry; nothing is overwritten. The dialog has an **As of** date (today
  or earlier — e.g. a statement date; not in a Closed Fiscal Year). The account's current balance is the entry with
  the latest date; for the same date, the one entered last counts — a mistake is corrected by entering the right
  balance again. **History** under the balance on the Bank Accounts page lists the entries with their change, who
  entered them and why. The **Bank balances** chart now includes these accounts (the balance carries forward between
  entries). On upgrade, each account's history is rebuilt from the audit log: its balance when it was created and
  every update since.
- **Fixed: a link from a fundraiser line to the Register** (1.6.0) opened the Primary account and the current Fiscal
  Year instead of the line's account with all dates; it now opens the right account again.

## 1.7.2 — 2026-10-08
No database migration.
- **Administrators cannot change their own roles on a server (#55).** In server mode, the *Security domain* and
  *Roles* of your own account are greyed out on the Users page, with the note "You cannot change your own security
  domain or roles. Another Administrator can change them for you."; a direct request is refused as well
  (`OWN_ROLES_LOCKED`). Your email address and display name can still be changed, and any Administrator can still
  change the roles of *other* users, other Administrators included. A local install (Windows, Mac, single user) is
  not restricted. Keep a second Administrator on a server so roles can always be changed.
- **Nobody can disable their own account (#55 follow-up, all installs).** On your own account the *Active* box is
  greyed out ("You cannot disable your own account."), and a direct request is refused (`OWN_ACCOUNT_DISABLE`).
  Disabling yourself signed you out at once, and an Administrator who meant to disable someone else could lock
  themselves out. Another Administrator can still disable you. (Disabling the *last* Administrator was already
  refused.)
- **Current and Available balances (#56, #57).** Two balances, defined the way the bank does:
  - **Current balance** is the real bank balance: only transactions that have cleared (have a Clear/Post Date).
    For a past date it counts what had cleared by that date. It is now the balance shown everywhere outside the
    Register: the Bank Accounts page and its totals, the Dashboard and its totals, the account dialogs and the *Bank
    balances* chart. **Numbers on these pages change after the upgrade when transactions are not cleared yet** —
    until now they included uncleared transactions.
  - **Available balance** includes everything written or deposited, cleared or not — what is truly available once
    everything has cleared. It is shown in the Register only, next to the Current balance. The running balance on
    each Register line is unchanged (Available basis).
  - **Opening balance of a Fiscal Year** (Register, Fiscal Year selected): the Available balance at the end of the
    day before the year starts, as before, so opening + the year's deposits − its withdrawals = the year's ending
    balance. Under it, **Bank $…** opens a bank reconciliation: the bank balance on that date, the outstanding items
    (written or deposited by then, not cleared by then) and the opening balance they add up to. Clearing last year's
    items later does not change it; it is fixed once last year is Closed.
  - The Register shows **Opening, Current and Available** for an open Fiscal Year (or no Fiscal Year), and
    **Opening and Ending**, each with its reconciliation, for a **Closed** one. A *To* date adds the Ending balance.
  - **New rule:** a Clear/Post Date cannot be earlier than the Transaction Date ("The Clear/Post Date cannot be
    earlier than the Transaction Date."), on new and edited transactions and transfers. Existing records are not
    changed; a record that breaks the rule has to be corrected the next time it is edited.
  - Account closure is unchanged (no uncleared transactions and a 0.00 balance — then both balances are equal).
    Accounts without a register keep their one manually maintained balance.
- **Dependency updates (Dependabot #94, #95).** TypeScript 5.6.3 → 5.9.3 (build only). FastAPI 0.141.1 → 0.142.2,
  SQLAlchemy 2.1.1 → 2.1.3, cryptography 50.0.1 → 50.0.2, charset-normalizer 3.5.1 → 3.5.2, MarkupSafe 3.0.3 →
  3.0.4. FastAPI 0.142 brings one new package, **opentelemetry-api 1.45.1** (Apache-2.0), now pinned and listed in
  THIRD-PARTY-NOTICES.txt. Dependabot's own pull request for the Python updates could not pass, because it cannot
  regenerate the notices file; it was replaced by a branch that does.
- **CHANGELOG:** 1.7.1 is dated 2026-10-08, the day it was released (it said 2026-10-07).

## 1.7.1 — 2026-10-08
Database migrations `0017` (no column added or removed; fills in missing display names and adds the rule to the
database) and `0018` (adds the bank account order). Rolling back to 1.7.0 needs the data snapshot the installer
takes before the upgrade (docs/upgrade.md).
- **Your name in the top bar (#46).** The top bar shows the signed-in user's **display name** instead of the
  username.
- **Roles moved out of the top bar (#50).** The list of roles next to the name is gone; the top bar is the name,
  the theme switch, reminders, *My account* and *Sign out*. **My account** now shows your username, email address
  and roles.
- **Every user has a display name (#47).** *Display name* is required when an Administrator creates a user and
  cannot be removed when editing one. It is stored without leading or trailing spaces and must be at least 3
  characters (at most 120, as before): "Display name is required." / "Display name must be at least 3
  characters." Existing users without a display name — or with one shorter than 3 characters — get their
  **username** as display name during the upgrade; all others are unchanged. The first Administrator created by
  the Initialization Wizard starts with the username too. The database enforces the rule as well. The Users list
  has a *Display name* column.
- **Audit and Fiscal Year Close reports — start and end pages for the fundraisers (#59).** When a report includes
  fundraisers, they now sit between a **"Start of fundraisers"** page and an **"End of fundraisers"** page, like
  each bank account's transactions since 1.6.7. Both pages name the Fiscal Year, the number of fundraisers, the
  first and the last one, and state the page range ("pages 36 to 42 of 42 (7 pages…)"), each pointing at the other;
  the start page lists the fundraisers in order. Every page in between shows **"Fundraisers - section page k of
  n"** at the bottom right. One fundraiser gets the two pages as well; a report without fundraisers is unchanged.
  The page range is recorded with the report in the audit log.
- **Bank accounts in the order you choose (#74).** On the Bank Accounts page a Budget Manager moves accounts up
  and down with the new **▲ ▼** buttons (mouse or keyboard; each button names its account for screen readers and
  the new position is announced, e.g. "Savings moved to position 1 of 3 in Checking & Savings."). The order is kept
  separately for *Checking & Savings* and *Investments and Other*, and is used on the Bank Accounts page, the
  Dashboard (also the balances chart) and in the Register's account list. The Primary account is not pinned — it
  goes wherever it is placed — and the Register still opens on the Primary account. After the upgrade each group
  lists the Primary account first and the others by name, as before; a new account is added at the end of its
  group (also an account whose type moves it to the other group). Only Budget Managers can change the order (also
  refused through the API); each change is recorded in the audit log (`BANK_ACCOUNT_ORDER_CHANGED`, with the
  order before and after). Totals are unchanged. Reports keep their own order.
- **Entity form — Email and Phone line up (#51).** The two labels and the two boxes are level; the hint stays under
  the Phone box and is shorter ("Any format, e.g. 555-123-4567. Shown as (555) 123-4567.").
- **Fixed: new bank account form lost what was typed after "+ New institution".** After a new institution was saved
  the form selected it a moment later — and put the other fields back to what they were when it was saved, so an
  account name typed in between disappeared. Found by an E2E run that failed once at this point.
- **Dependabot no longer proposes major versions (#80).** When 1.6.8 switched Dependabot on, it opened a pull
  request for every major upgrade it could find (React 19, TypeScript 7, Vite 8, …) and one for `pydantic_core`
  alone; none of them could pass the tests. Major upgrades are now left to be planned as issues, and
  `pydantic_core` is only updated together with `pydantic`. The weekly grouped minor and patch updates are
  unchanged, and security updates are not held back by the new rules — also when the fix is a major version.
  No change to the application.
- **Documentation after the rename.** New quick guide *What's new in 1.7* (the new name, and what to do on a
  server, a Windows PC and a Mac). The 1.4, 1.5 and 1.6 guides use the name PennyWarden; the README's *Origin*
  paragraph, docs/deployment.md and docs/implementation-notes.md record both renames.
- **Mac installation guide with pictures (#61).** New page *docs/install-macos.md*: download, copy to
  Applications, and the one-time *Open Anyway* step in System Settings, each with an illustration marking where to
  click; the shorter right-click → *Open* way for macOS 14 and earlier; upgrading; and what to do when something
  looks different. The README and docs/deployment.md link to it. The illustrations are drawings (marked
  "Illustration"), made by `scripts/macos_install_mockups.mjs`.

## 1.7.0 — 2026-10-07
**The application is renamed to PennyWarden** (#70). Another product in the financial field already uses the name
Fundwarden. This release contains the rename and nothing else: no database migration, no change to data, settings
or the way anything works. The gold coin with the keyhole stays.
- **What you see.** *PennyWarden* in the browser tab, on the sign-in page, in the top bar, in reports, in the Mac
  window and in the documentation. New backups are named `pennywarden-backup-…`; backups made as Fundwarden restore
  as before. Two-step verification keeps working — the entry in your authenticator app keeps its old label; new
  set-ups are labelled *PennyWarden*.
- **Downloads.** `PennyWarden-linux-x64-portable.tar.gz` (command `pennywarden`), `PennyWarden-windows-x64.zip`
  (`PennyWarden.cmd`), `PennyWarden-<version>-windows-x64.exe`, `PennyWarden-<version>-macos-arm64.dmg`
  (`PennyWarden.app`). The repository is `github.com/kretherford0983/PennyWarden` — **rename it on GitHub before
  installing a 1.7.0 build**; the old address is forwarded.
- **Server installs migrate themselves.** Run the normal upgrade command. The installer finds the Fundwarden
  installation, stops it, **copies** `/var/lib/fundwarden` to `/var/lib/pennywarden` (compared file by file),
  installs the service `pennywarden` under `/opt/pennywarden` on the same port and disables `fundwarden`. The old
  installation is not changed: going back is `systemctl disable --now pennywarden && systemctl enable --now
  fundwarden`, and the installer does that by itself when PennyWarden does not start. Remove the old installation
  with the checklist in docs/upgrade.md (*Cleanup after the rename to PennyWarden*) when you are sure. A server that
  still holds the stopped installation from before 1.6.6 (`fmpoc`) is handled too: the one in service is migrated.
- **Windows, Mac and Linux PCs.** At its first start 1.7.0 renames the default data folder in place
  (`…\Fundwarden` → `…\PennyWarden`); a folder you chose yourself is never touched. On a Mac the *Open Anyway* step
  is needed once more, because macOS sees a new app.
- **Docker.** Image `pennywarden`, volume `pennywarden-data`; docs/upgrade.md has the three commands that copy the
  old volume.
- **For scripts.** The rarely used `install.sh` overrides are now `PENNYWARDEN_REPO`, `PENNYWARDEN_API`,
  `PENNYWARDEN_DOWNLOAD` and `PENNYWARDEN_CONFIG`. `install.sh --version v1.6.8` (or older) still installs that
  release under the name it had.
- Not renamed (internal): the database file `fmpoc.sqlite3`, the log file, the `FM_*` settings, the `.fmbak` format.

## 1.6.8 — 2026-10-07
Maintenance of the build pipeline, repository security automation, one sign-in fix and two small hardening changes
from the first CodeQL results. No database migration and no change to data or settings.
- **Fixed: sign-in refused with "Missing or invalid CSRF token." (#68).** The sign-in page asks the server for its
  form token when it opens and again when **Sign in** is pressed. When Sign in was pressed before the first answer
  had arrived — a password manager that fills in and submits at once, or a slow connection — the two requests each
  got their own token, the browser kept one and the page sent the other, and a correct username and password were
  refused once (a second attempt worked). The page now never sends two of these requests at the same time. Found by
  an E2E run that failed at exactly this point; a test now plays the overlap deliberately.
- **GitHub Actions on Node.js 24 (#48).** The workflow actions ran on the deprecated Node.js 20 runtime and were
  being forced onto Node.js 24 with a warning on every run. They now use the versions built for Node.js 24:
  `actions/checkout@v7`, `actions/setup-node@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7` and
  `actions/download-artifact@v8`. The Node.js version that builds the application (22) is unchanged.
- **Linux jobs pinned to Ubuntu 26.04 (#49).** GitHub moves `ubuntu-latest` to Ubuntu 26.04 from 2026-10-19. The
  five Linux jobs (tests, promotion rules, packages, assemble, publish) now name `ubuntu-26.04`, so the move happens
  on our schedule and is proven by the pull request's own run. The E2E tests use **Playwright 1.63.0** (was 1.56.1,
  which cannot install its browser on Ubuntu 26.04). Returning to `ubuntu-latest` is a later one-line change.
- **Weekly security check (#64).** New workflow `security`: every Monday (and on demand from the Actions tab) GitHub
  runs the dependency vulnerability checks and the security tests on `main`. A new advisory fails the run and GitHub
  emails the repository owner, so it is noticed between releases — not, as with 1.6.7, at the release pull request.
- **Dependabot (#65).** `.github/dependabot.yml`: weekly update pull requests into `develop` for the Python,
  JavaScript and GitHub Actions dependencies — minor and patch updates grouped into one pull request per group,
  major versions separately, at most 5 open per group. The promotion rules now accept `dependabot/*` branches into
  `develop` (and only there). docs/branching.md describes how such a pull request is handled.
- **Demo data script (#66).** `scripts/demo_data.py` no longer prints the demo password when it finishes (reported
  by CodeQL as clear-text logging); it points to the `PASSWORD` constant in the script instead. The password was
  always a made-up value in a public file — nothing was exposed.
- **First CodeQL results reviewed (#66).** Four alerts, none exploitable. Two led to small changes: the pattern that
  reads a phone extension (`x204`, `ext 204`) no longer does needless repeated work on a long run of spaces (the
  field is limited to 40 characters, so this was never noticeable; the same numbers are accepted), and the
  pre-sign-in form token cookie is now written only when the server generates a new token — a browser that already
  has one gets it back without the cookie being set again, and a cookie that is not one of our tokens is replaced.
  The other two ("clear-text storage of sensitive information") point at the session cookie and the trusted-browser
  cookie; sending those tokens to the browser as HttpOnly, SameSite=Strict cookies is how sign-in sessions work (the
  server stores only a hash), so they are dismissed as false positives.
- **Issue templates.** New issue → *Enhancement*, *Feature* or *Bug* opens with the headings used for planning
  (problem, proposed behavior, acceptance criteria, out of scope, open questions) and applies the label.

## 1.6.7 — 2026-10-06
Recurring organization reminders, a Mac app, account start and end pages in the audit report, register filters,
phone number formatting, cash count sheet refinements and a position for people. Database migrations `0014`,
`0015` (new optional columns only) and `0016` (tidies stored phone numbers). Rolling back to 1.6.6 needs the data
snapshot the installer takes before the upgrade (docs/upgrade.md).
- **Recurring organization reminders.** An organization reminder can **repeat every N days, weeks, months or
  years**, optionally **until** an end date (New reminder → *Repeat*). Each occurrence is its own reminder with its
  own resolution note. **Resolving one creates the next**, due one interval after the *scheduled* due date — not the
  day it was resolved — so a monthly reminder stays on its day of the month (the 31st falls on the last day of
  shorter months). In the Resolve dialog, *Stop repeating after this one* ends the series; so does deleting the
  upcoming occurrence. Reopening a resolved occurrence takes back the next one it created (refused once that next
  one has itself been resolved). Personal reminders stay one-time. Existing reminders are unchanged.
- **Audit and Fiscal Year Close reports — account start and end pages.** When the report covers more than one bank
  account, each account's transactions now sit between a **"Start of transactions"** page and an **"End of
  transactions"** page. Both name the account, its number of transactions, deposits, withdrawals, first and last
  transaction, and state the account's page range ("pages 4 to 9 of 12 (6 pages…)"), each pointing at the other.
  Every page in between shows the account and **"section page k of n"** at the bottom right, so a reviewer can see
  which account a page belongs to and that no page is missing. A report for a single account is unchanged. The
  page range of each account is also recorded with the report in the audit log.
- **Mac app (Apple Silicon).** New download `Fundwarden-<version>-macos-arm64.dmg` for Macs with an M1 or later
  chip (macOS 11+): open the disk image, drag **Fundwarden** to Applications and open it. A small Fundwarden window
  shows the address, opens the browser and has **Quit**; closing the window stops Fundwarden. Data is kept in
  `~/Library/Application Support/Fundwarden`, so replacing the app with a newer one keeps everything. Like the
  Windows .exe, the app is **not signed with a paid developer certificate**: the first time, macOS says it could
  not verify the app — open *System Settings → Privacy & Security* and click **Open Anyway** (once). The steps are
  in *Read me first* inside the disk image and in docs/deployment.md. Built and smoke-tested by CI on a macOS
  arm64 machine with every build.
- **Documentation.** The README on the project page now presents what Fundwarden does: the core features, each
  with a screenshot (dashboard, budgets, register, audit report, closing the year, fundraisers, reminders), and a
  table of all capabilities. The screenshots come from a made-up organization: `scripts/demo_data.py` fills a new,
  empty installation through the normal API and `scripts/readme_screenshots.mjs` retakes them.
- **Fiscal Year documentation review — links to the Register.** The transaction number of every item in the
  documentation review is now a link: it opens the Register on that bank account (all dates), scrolls to the
  transaction, highlights it and opens its details — where a document can be attached right away.
- **Register — Attachments filter.** A new **Attachments** filter next to Status: *All* (default), *Yes* (only
  transactions that have an attachment, on the transaction or on one of its lines) or *No* (only those without).
  It counts exactly what the paperclip in the row counts, so a transaction marked "no attachment will be
  provided" is listed under *No*. It combines with the other filters; the balances stay those of the whole register.
- **Register — Clear filters.** A **Clear** button next to the register's filters puts Fiscal Year, Type, Status,
  Attachments, From, To and Search back to how the register opens (the current Fiscal Year, everything else
  empty). The chosen bank account stays. The button is greyed out when no filter is set.
- **Entity phone numbers.** Type a phone number any way you like — `5551234567`, `555-123-4567`, `555.123.4567`,
  `(555) 123-4567`, with or without a leading 1. It is stored as plain digits and always shown as
  **(555) 123-4567**; the field tidies itself when you leave it. An extension (`x204`, `ext 204`, `#204`) is kept
  and shown as `x204`; a number from another country is entered with a leading `+` and kept as typed digits.
  Anything else is refused with a hint. Database migration `0016` rewrites the numbers already stored that are
  clearly 10-digit numbers; any other existing value is left untouched and can still be edited.
- **Position of a person.** An individual Entity can have a **Position in the organization** (for example
  "Treasurer"; optional, set by a Budget Manager or Register User on the Entity). When that person is chosen as a
  signer on the **audit review signature page** or the **cash count sheet**, the position is filled in as the title.
  It can still be changed or cleared for that one print. Not used anywhere else.
- **Cash count sheet — chosen signers.** A chosen signer now gets one long signature line running across to the
  date, with the name (and title) printed under it — no "Signature" / "Printed" labels and no empty gap. Rows left
  empty are unchanged (Signature, Printed, Date to fill in by hand).
- **Cash count sheet — dialog.** Starts with two empty rows and offers *+ Add signature line* right away (still at
  most three empty rows, or two next to chosen signers, and five rows in total).
- **Installer fix.** `curl …/releases/latest/download/install.sh | sudo bash` (without `--version`) stopped with
  "no release found": GitHub answers the release lookup on one line and the installer only understood the
  multi-line form. It now understands both. (Installing with `--version <tag>` was not affected.)
- Build: a build tool's helper library (`source-map-js`, used only while building the web interface and not part
  of what is installed) is updated to 1.2.2 after a security advisory published on the day of the release
  (GHSA-68fv-2mgg-jv7q) stopped the release check.
- Build: the Mac app's smoke test no longer fails at random ("LICENSE is not bundled" on one build of develop):
  it searched the page while still downloading it.
- Build: the browser tests wait longer for the page after signing in (a slow build machine failed one run of 1.6.6).

## 1.6.6 — 2026-10-02
**First production release, under a new name: Fundwarden.** The application leaves its proof-of-concept names
(*Financial Management POC*, *Freedger*, `fmpoc`) behind. No database change; nothing about how you work changes.
Everything from 1.1 to 1.6.5 (sections below, kept as written) was published on the test channel only.
- **New name everywhere you see it:** browser tab, sign-in page, top bar, PDF properties, authenticator entry for
  new two-step set-ups (existing entries keep working and keep their old label), backup file names
  (`fundwarden-backup-….fmbak`; older backups restore as before) and the recovery-codes file.
- **App icon:** a gold coin with a keyhole — browser tab (favicon), phone home-screen icon and the Windows `.exe`.
- **Downloads renamed:** `Fundwarden-<version>-windows-x64.exe`, `Fundwarden-windows-x64.zip` (start
  `Fundwarden.cmd`), `Fundwarden-linux-x64-portable.tar.gz` (program `fundwarden`).
- **Linux servers:** service, system user and folders are now `fundwarden` (`/opt/fundwarden`,
  `/var/lib/fundwarden`, `/var/backups/fundwarden`). The normal upgrade command migrates an existing `fmpoc`
  installation: the data is *copied* (and compared) to the new place, the old service is stopped and disabled and
  **left in place**, so going back is one command; if Fundwarden does not start, the installer switches back by
  itself. Removing the old installation afterwards is a short manual checklist: docs/upgrade.md,
  *Cleanup after the rename*.
- **Windows:** the data folder `%LOCALAPPDATA%\FinancialManagementPOC` is renamed to `%LOCALAPPDATA%\Fundwarden`
  at the first start (in place; nothing is copied).
- **Installer:** `install-server.sh` reads the health-check port from the existing `config.toml` and takes its data
  snapshot before every upgrade even when the service was stopped; `install.sh` can still install a release from
  before the rename (`--version <tag>`).
- **Cash count sheet — signature rows.** The sheet is meant to be printed before it is known who will count. Each
  person now gets one row across the page: **Signature**, **Printed** name and **Date**, with room to write. A row
  left empty in *Cash count sheet…* is filled in by hand; a chosen signer's name is printed on the *Printed* line.
  The dialog starts with three empty rows. Up to five rows; at most three may be empty, or two next to chosen
  signers. Always two lines for notes. (Before: a single line captioned "Name and title".)
- **Cash count sheet — checks.** Page 1 now lists 13 checks, level with the 13 bill and coin lines, which leaves the
  room for notes and signatures. An optional **page 2** (on by default) has 30 more check lines and their own total:
  print it on the back with two-sided printing, as a second sheet, or leave it out when it is not needed.
- The source code moved to `github.com/kretherford0983/Fundwarden` (the old address redirects).
- Unchanged on purpose (internal): Python package `fmpoc`, `database/fmpoc.sqlite3`, `logs/fmpoc.log`, `FM_*`
  settings, the `.fmbak` format.

## 1.6.5 — 2026-10-02
Polish and documentation. Beta: test channel only. No database change.
- **Documentation** prepared for the first production release (planned: 1.6.6): README, deployment, upgrade, backup
  and branching guides. Until that release exists, the `releases/latest` install command does not work yet — use a
  pre-release's own address (shown in its release notes).
- **Dashboard bank account balances** (GitHub issue #15): *Checking & Savings* and *Investments and Other* are now
  separate tables with their own heading and subtotal and space between them, and the total of all accounts stands
  on its own below — matching the Bank Accounts page.

## 1.6.4 — 2026-10-02
Two fundraiser additions. Beta: test channel only.
- **CR-037 Cancelled fundraisers.** A Budget Manager can **mark a fundraiser as cancelled** (a reason is required)
  when it did not take place as planned, and **reinstate** it later. The fundraiser shows the status *Cancelled* and
  the reason on its page, in the lists, in its report and therefore in the End of Year Audit and Fiscal Year Close
  reports. Expenses and deposits already made stay listed and counted; buckets, documents and everything else keep
  working. Recorded in the audit log. Database migration `0013` (three new columns).
- **CR-038 Cash count sheet.** *Cash count sheet…* on a fundraiser's page opens a one-page PDF to print and fill in
  by hand: date and time of the count, a grid for bills and coins, a list for checks, **Cash total / Check total /
  Total counted** (the totals can be used on their own), notes, and signature lines with dates — for up to five
  chosen individuals (with optional titles) or three blank lines — under a statement that the signers agree with the
  amounts. Scan the signed sheet and add it under *Fundraiser documents*.

## 1.6.3 — 2026-10-02
Reminders and notifications. Beta: test channel only.
- **CR-036 Reminders.** A bell in the top bar shows how many reminders are due; **Notifications** lists them (Due,
  Upcoming, Resolved), and the dashboard shows due reminders in a new *Notifications* section (at the top by default;
  it can be hidden or moved with *Customize dashboard*).
  - **Personal reminders** — Budget Managers and Register Users set them for themselves; nobody else sees them.
  - **Organization reminders** — set by Budget Managers; shown to every financial user and to Auditors once due.
    Budget Managers and Register Users resolve them; Budget Users and Auditors see them read-only until they are
    cleared.
  - A reminder has a due date, optionally *show N days before*, details and a link to a Fiscal Year, budget or bank
    account. Once shown it stays until it is **resolved** (optional note); a resolved reminder can be reopened.
    It can be edited or deleted only before it is shown. One-time reminders only; no e-mail.
  - Everything is recorded in the audit log. Database migration `0012` (additive).

## 1.6.2 — 2026-10-01
Fundraiser module, part 3: the fundraiser report. Beta: test channel only. No database change.
- **CR-035 Fundraiser report.** **Report (PDF)** on a fundraiser's page (everyone who can see the fundraiser):
  event, budgets and filter; income, expenses, net and return; cash float and excluded amounts; breakdown per Fiscal
  Year; buckets; every counted transaction line; excluded lines with their reasons; then the fundraiser documents and
  the transactions' attachments reproduced.
- The same section can be added to the **End of Year Audit** and **Fiscal Year Close** reports (*Include
  fundraisers*, ticked by default when the module is on): all non-archived fundraisers with a budget in that Fiscal
  Year, after the transactions and before the signature page. A fundraiser spanning two Fiscal Years is shown complete
  in both years' reports, with that report's year marked. The Close report stored automatically when a Fiscal Year is
  closed includes them too.

## 1.6.1 — 2026-10-01
Fundraiser module, part 2: managing a fundraiser's transactions. Beta: test channel only.
- **CR-034 Managing a fundraiser** (Budget Managers and Register Users; everything is recorded in the audit log):
  - **Buckets** — sub-categories such as *Food sales* or *Raffle*. Assign a transaction line to a bucket, or split it
    across buckets by amount (*Manage* on the line). Each bucket shows income, expenses and net; whatever is not
    assigned is shown as *Unassigned*. New chart: income, expenses and net per bucket.
  - **Cash float** — mark the cash taken out for the cash box (*Cash float out*, on a withdrawal) and the float coming
    back inside a deposit (*Cash float returned*), each with an amount. Those amounts are left out of the fundraiser's
    income and expenses and shown separately.
  - **Exclude a line** that does not belong to the fundraiser (a reason is required); it can be included again.
  - **Fundraiser documents** — flyers, permits, tally sheets (PDF/JPG/PNG, 5 MB) on the fundraiser page; the
    transactions' own attachments are still listed below them.
  - Lines of a closed Fiscal Year are frozen. Removing a budget from a fundraiser drops the buckets, classifications
    and exclusions of its lines. A fundraiser with buckets, classifications, exclusions or documents can be archived
    but not deleted.
  - Database migration `0011` (additive).

## 1.6.0 — 2026-10-01
First feature release of the 1.6 line: the optional Fundraiser module (core). Beta: test channel only.
- **CR-033 Fundraiser module.** An Administrator turns it on under System/About → *Optional modules*; it then appears
  in the menu of Budget Managers, Budget Users, Register Users and Auditors (turning it off hides it and keeps the data).
  - **Budget Managers** create a fundraiser as soon as it is agreed — name, description and the event date(s); budgets
    can be added later. Up to one income and one expense budget per Fiscal Year, from at most two adjacent Fiscal
    Years: a Fiscal Year's budgets can be chosen once it is set up and open, when the event is inside it or within
    3 months of its start or end (e.g. preparation in November for a January event). A fundraiser for an event in a
    closed Fiscal Year cannot be set up; budgets of a closed Fiscal Year are frozen. Fundraisers can be archived, and
    deleted while nothing depends on them.
  - **What counts:** every active line allocated to the chosen budgets (a parent budget includes its sub-budgets),
    whatever its date; optionally only lines whose description contains a filter text (or matches a regular
    expression). Warnings for an "Other" budget, a parent budget, a filter and a budget shared with another fundraiser;
    the form previews how many lines will be included.
  - **Everyone with access** sees the fundraisers of a Fiscal Year (or *Upcoming — no Fiscal Year yet*) and each
    fundraiser's details: income, expenses, net and return, a per-Fiscal-Year breakdown, charts (cumulative income and
    expenses with the event marked; income vs expenses), every included transaction with a link to the Register, and
    the transactions' attachments.
  - Everything is recorded in the audit log. Database migration `0010` (additive).
- Register: a link can open a bank account's register with a search filled in (used by fundraiser lines).
- New dependency google-re2 (BSD) for regular-expression filters that can never hang the server.

## 1.5.0 — 2026-10-01
Polish of existing features and easier installation; nothing new in the data model except one per-user setting. Beta: test channel only.
- **Sign-in from a bookmarked page** (found testing 1.4.1): signing in — including two-step verification — now always
  happens on the dashboard address, so a bookmark such as `/about` or `/users` leads to sign-in, then two-step
  verification (or its setup), then the dashboard. A "two-step verification required" answer from the server shows the
  two-step screen instead of the login page.
- A page left open while the server is upgraded now reloads itself once to pick up the new version (API responses name
  the page build they belong to); the page itself is never cached.
- **HF-001** Right after setting up a new installation (or on a slow computer), the sign-in page could briefly appear
  and replace the security token of the new session, so the next action failed ("Missing or invalid CSRF token"). The
  page no longer flashes and a late sign-in token can no longer overwrite the session's token.
- **CR-028 Bank Accounts in two tables.** The Bank Accounts page shows *Checking & Savings* (CHECKING and SAVINGS
  accounts) and *Investments and Other* (every other type) as separate tables, each with a total of its active
  accounts. The dashboard's bank balances table uses the same two groups with a subtotal for each, then the total of
  all accounts.
- **CR-029 Preview the audit signature page.** With *Include audit review signature page* ticked, *Preview signature
  page* opens just that page as a PDF (with the chosen wording and signers) before the full report is generated.
- **CR-030 Charts fill the space.** Charts are placed in two columns that each fill from the top, so a short chart
  no longer leaves a gap next to a tall one (one column on narrow screens).
- **CR-032** The backup passphrase and its confirmation fields line up even when only one has a hint.
- **CR-031 Customize the dashboard.** Financial users and Auditors can choose which dashboard sections are shown and
  in what order: **Customize dashboard** → a checkbox and ↑/↓ buttons per section (Current Fiscal Year, Budget, Bank
  account balances, Attention, Charts and, for Auditors, Review summary). Saved for your account; **Reset to
  default** restores the standard layout. Database migration `0009` (one new column; existing users keep the
  standard layout).
- **CR-026 Windows: one file.** Every release has `Freedger-<version>-windows-x64.exe` — download and double-click
  (local mode, opens the browser; data stays in `%LOCALAPPDATA%\FinancialManagementPOC`). It is not code-signed, so
  SmartScreen may ask: *More info → Run anyway*. The portable .zip is still published. Before a release is published,
  the .exe and the .zip are started on a Windows machine and checked (health, version, web page, license).
- **CR-027 Linux: one command.** `curl -fsSL https://github.com/kretherford0983/Freeger/releases/latest/download/install.sh | sudo bash`
  installs or upgrades a server: it picks the newest production release (while in beta: the newest test
  pre-release, with a notice), verifies the checksums and runs that release's `install-server.sh` (same snapshot,
  rollback copy and untouched `config.toml` as before). `--channel`, `--version` and `--port` options; the port of an
  existing installation is read from its `config.toml`. See docs/deployment.md.
- **License: AGPL-3.0.** Freedger is now free software under the GNU Affero General Public License v3.0 (`LICENSE`).
  `THIRD-PARTY-NOTICES.txt` lists every bundled component with its license; both files are in every package. The
  sign-in page, My Account and System/About show the license and a *Source code* link to the exact commit of the
  build. Runtime dependencies, including indirect ones, are now pinned so packages contain exactly what the notices
  list (CI checks the notices are current).

## 1.4.1 — 2026-09-30
The rest of the 1.4 plan (decisions in docs/implementation-notes.md §1a). Beta: test channel only.
- **CR-016 Audit review signature page.** Reports → End of Year Audit → *Include audit review signature page* adds a
  last page with a blank date line, the wording and a signature line for up to five signers (individual Entities,
  each with an optional title, printed as "Jane Doe, Trustee"). Choose the built-in default wording, one of up to four
  saved wordings (shared by the organization, each with a Delete button) or new wording, which can be saved for future
  use. The variables {FY} (Fiscal Year dates), {ORG} (organization) and {FYE} (Fiscal Year end date) are filled in;
  unknown variables are refused. Saving and deleting wordings is recorded in the audit log.
- **CR-020 Dashboard charts.** The dashboard (financial roles and Auditors) has a *Charts* section for a chosen Fiscal
  Year: income by budget (donut), monthly expenses (bars) with income (line), expense budgets budgeted vs spent, bank
  balances at each month end (per account and total), expenses by budget (donut) and cumulative net. **Choose charts**
  shows or hides each chart; the choice is saved per user (default: the first three). Every chart has a tooltip on
  hover and a *Show data table* view. VOID transactions and transfers are left out; months follow the Fiscal Year.
- **CR-018 Two-step verification (MFA).** Sign-in asks for a 6-digit code from an authenticator app after the
  password. Setup shows a QR code and a key to type in by hand, then 10 one-time **recovery codes** (shown once; new
  ones only by setting it up again). **On a server install it is required for every user** — everyone is asked to set
  it up at their next sign-in; on a local (desktop) install it is optional. "Trust this browser for 30 days" skips the
  code on a private computer. My account → *Two-step verification*: change authenticator, remove trusted browsers.
  Users (Administrator): *Reset two-step* (reason required). A locked-out sole Administrator can be reset on the
  server with `FinancialManagementPOC reset-mfa --user NAME`. Passkeys follow in 1.6.
- **CR-023 Backup.** System/About → *Backup / Restore* (Administrators): one encrypted `.fmbak` file with the
  database, all attachments and the encryption key (not `config.toml`), protected by a passphrase you choose.
- **CR-025 Restore.** Upload a backup, enter its passphrase, your password and `RESTORE`: the current data is replaced,
  kept as a safety copy in `pre-restore/`, the application reloads itself and everyone signs in again with the
  accounts from the backup. Progress is shown step by step; any failure leaves (or puts back) the current data.
- **CR-024 Restore when setting up.** The initialization wizard offers *Restore from a backup instead*, to move an
  installation to a new server. See docs/backup-restore.md.

Upgrade notes: database migrations `0006` (table `signature_template`), `0007` (column `app_user.dashboard_charts`)
and `0008` (tables `user_mfa`, `mfa_recovery_code`, `trusted_device`; column `auth_session.mfa_pending`) are
additive. Users already signed in stay signed in; on a server install each user sets up two-step verification at their
next sign-in (have your phone ready when you first sign in after the upgrade). New folders in the data directory:
`backup-work/` (temporary) and `pre-restore/` (safety copy after a restore).

## 1.4.0 — 2026-09-30
Change requests CR-017, CR-019, CR-021 and CR-022 (decisions recorded in docs/implementation-notes.md §1a). The rest of
the 1.4 plan — audit signature page (CR-016), MFA (CR-018), dashboard charts (CR-020) and backup/restore
(CR-023 … CR-025) — follows in **1.4.1**. Beta: pre-release on the test channel only (no production release is
planned before 1.6).
- **CR-017 Documentation review.** A transaction (or split allocation) marked "no attachment will be provided" **with a
  reason** now counts as documented: it no longer appears in the Fiscal Year documentation review, the closing
  warnings or the dashboard count. A mark without a reason is still listed. Transfers (which carry the reason
  "Internal transfer between accounts") are no longer listed.
- **CR-019 Income budgets.** An income budget that received more than budgeted shows **+$X above budget** in green
  (Budgets page, dashboard, budget selector and the PDF reports) instead of a negative remaining amount, and is no
  longer an "over budget" closing warning. Expense budgets are unchanged.
- **CR-021** The dashboard's bank account balances show a **Total** of all listed accounts.
- **CR-022** **My account → About** shows the application version and build (e.g. *test build #12*) to every user.
  System/About (Administrators) shows the same plus the bind address; other users no longer receive the bind address
  and port from the About API.

## 1.3.0 — 2026-09-29
Change requests CR-007 … CR-015 (decisions recorded in docs/implementation-notes.md §1a):
- **CR-007 Fiscal Year document types.** Fiscal Year documents are *Approval document*, *Audit Signoff* or *Other*.
  Approving a Fiscal Year needs an Approval document — or the "No approval document" mark (strong warning, optional
  reason), which is then a Fiscal Year review warning. Closing needs an Audit Signoff (an "other" document no longer
  counts) and an Approval document unless the mark is set. Budget Managers can change a document's type while the
  year is open (audited); uploading an Approval document clears the mark automatically.
- **CR-008 Fiscal Year Close report.** New PDF on the Reports page: the audit report with the Fiscal Year documents
  placed after the Fiscal Year review and before the budgets and transactions. A copy is generated automatically when
  the year is closed and kept as a permanent, system-generated Fiscal Year document (if it cannot be produced the
  closing is not performed). The End of Year Audit report no longer includes the Fiscal Year documents.
- **CR-009** Split-allocation attachment lists and PDF captions are labelled "<Entity> - <Budget>"
  (e.g. "Bob Smith - 4000 Donations"; the transaction's entity is used when the allocation has none).
- **CR-010** Files can be attached while entering or editing a transaction — for the transaction and for each split
  allocation. They upload right after saving; any file that fails is named and can be added again from the register.
- **CR-011 Duplicate protection.** Every form is locked with "Saving…" while it saves; each create form sends a
  one-time request key so a repeated submit returns the record already created; a *possible duplicate* confirmation
  appears for a transaction with the same account, date, type, amount and entity. A check number can be used only once
  per account — voided checks keep their number. A wrongly entered number on a VOID record is fixed with
  **Correct check number…** (clear or change, reason required, audited, noted on the record).
- **CR-012 Missing check review.** Register → Fiscal Year reviews lists gaps in each account's check sequence (from
  the lowest to the highest recorded number; VOID records count as recorded). Resolve by entering the transaction,
  recording a zero-dollar VOID for the number, or "Confirm not missing" with a note. Gaps are a closing warning only.
  Check numbers repeated before 1.3 are listed for clean-up.
- **CR-013** The top bar and left navigation stay in place; only the page content scrolls.
- **CR-014** The left navigation collapses to icons («/»); the choice is remembered per user.
- **CR-015** The register header (title, account, buttons, filters, balances) and the column headings stay on screen
  while scrolling (normal scrolling on very small windows).

Upgrade notes: database migration `0005` is additive (new tables `request_key`, `check_number_acknowledgement`; new
columns on `attachment`, `fiscal_year`, `app_user`). Existing Fiscal Year documents become "Other": before closing an
open Fiscal Year, mark its signoff document as **Audit Signoff** (and its approval document as **Approval**).
`config.toml`, the key and attachments are not touched. See docs/upgrade.md.

## 1.2.1 — 2026-09-29
Corrections requested by the product owner after reviewing 1.2.0:
- **CR-002 — End of Year Audit PDF layout.** Page 1 is a title page; page 2 is the *Fiscal Year Review*
  introduction (activity summary per account, closure readiness, documentation review); pages 3–n list the budgets;
  then **every transaction gets at least one page** with its headline fields at the top — *Transaction date, Entity,
  Transaction type, Amount, Description, Clear Date, Notes* — and **each attachment reproduced underneath, scaled to
  the 8.5×11 page width** (images drawn; PDF attachments embedded page by page as vector content, landscape/legal
  pages scaled to fit). Every page of the report is US Letter. The transaction index page was removed. The Entity
  activity report and its CSV are unchanged.
- **CR-003 — Transfers.** The transfer form has an **Entity** field; the generated descriptions read
  `Transfer to|from <masked account> for <selected Entity>` (the organization/workspace name when no Entity is chosen),
  and the Entity is recorded on both legs. Legs remain locked together (voiding one voids both) as before.
- **CR-005 — Split documentation rule** is now exactly: if the transaction (parent) has **no** attachment **and** is
  not marked "no attachment", every allocation (child) needs an attachment **or its own "no attachment" mark**;
  if the parent has an attachment or the mark, the allocations need neither and are not reviewed.
  Split allocations therefore get their own **"No attachment will be provided for this allocation"** checkbox
  (with the same warning and optional reason); uploading a file to that allocation clears it automatically.

Upgrade notes: database migration `0004` **adds** four columns to `transaction_allocation` (per-allocation
no-attachment flag, reason, who/when); existing rows are not changed. `config.toml`, the key and attachments are
untouched. See docs/upgrade.md.

## 1.2.0 — 2026-09-29
New features (change requests CR-002 … CR-006):
- **Reports** (new menu item for all financial roles and Auditors):
  - *End of Year Audit report* — one printable PDF: Fiscal Year budget (Q1–Q4, actuals, remaining), closure/review
    summary, transaction index, then **every transaction of the year on its own page followed immediately by its
    attachments** (images rendered, PDF attachments merged page-for-page, SHA-256 verified), then the Fiscal Year
    supporting documents. Options: one account or all, include/exclude VOID. Generation is audited.
  - *Entity activity report* — deposits and withdrawals per entity for an account (or all accounts) and date range,
    with per-transaction detail, print view and CSV export. Transfers are shown separately.
- **Transfers** — "Transfer…" button in the Register records a withdrawal in the source account and a deposit in the
  destination account (linked; descriptions generated as `Transfer to|from <masked account> for <organization>`;
  Budget 0, so budgets are unaffected). Voiding either side voids both; per-side clear date and notes stay editable.
- **Searchable entity picker** in the transaction form (type to filter by name or Entity Number; keyboard friendly).
- **"No attachment will be provided" checkbox** on transactions, with a warning when ticked and an optional reason.
  Adding an attachment later clears the mark automatically (audited).
- **Documentation review** on the Fiscal Year page, in closure-readiness warnings, on the dashboard and in the audit
  report: transactions without supporting attachments and transactions marked "no attachment". Warnings only —
  never a blocker for approval or closure.
- Budget 0 is now shown as inflows/outflows (transfers post both directions).

Upgrade notes: database migration `0003` adds columns only (existing rows untouched). New runtime libraries:
reportlab, pypdf (bundled in the packages). See docs/upgrade.md.

## 1.1.1 — 2026-09-28
- **CR-001 (change request): correct the Transaction Date of a VOID transaction.** Register Users can use
  **Register → expand a VOID row → Correct date…** (API `POST /api/transactions/{id}/void-date`). Only the date changes;
  the record stays VOID with zero balance/budget effect and the change is audited (`TRANSACTION_VOID_DATE_CORRECTED`).
  For a zero-dollar VOID accountability record, its protected Budget 0 allocation follows the new date's Fiscal Year.
  Closed Fiscal Years stay immutable (a record in a closed year cannot be changed, and a record cannot be moved into one).
- Zero-dollar VOID records dated inside a Closed Fiscal Year are now refused instead of attaching to the nearest open year.
- New portable Linux build (`packaging/build_linux_portable.sh`, glibc ≥ 2.27) and server installer
  (`packaging/linux/install-server.sh`).
- No database schema change (no new migration); existing data, `config.toml` and the encryption key are untouched by the upgrade.

## 1.1.0 — 2026-09-28
- Initial implementation of the benchmark v1.1 POC.
