<h1><img src="frontend/public/favicon.svg" alt="" width="36" align="top"> PennyWarden</h1>

**A free, self-hosted financial ledger for small organizations** — clubs, booster groups, associations, parent
organizations and similar bodies that keep a checkbook, a budget and an annual audit. PennyWarden runs on your own
Windows PC, Mac or Linux server; your data stays in one folder you control. No subscription, no cloud account.

**[Latest release and downloads](https://github.com/kretherford0983/PennyWarden/releases/latest)** (called *Fundwarden* from 1.6.6 to 1.6.8) · [pennywarden.org](https://pennywarden.org) ·
[Install](#install) · [Documentation](#documentation) · [Changelog](CHANGELOG.md)

<p align="center">
  <img src="docs/screenshots/readme/dashboard.png" alt="The PennyWarden dashboard: due reminders, the current Fiscal Year, budget totals, bank balances and charts" width="900">
</p>

<sub>All screenshots show a made-up organization (`scripts/demo_data.py`).</sub>

> **New in 2.4: [Invoices](#invoices-optional-invoices-module-240).**
> - Bill members and customers from your own product catalog, with sales tax, discounts and your own numbering.
> - Print or email the invoice PDF; batch invoicing for dues; customer statements and a payment stub.
> - Payments recorded once, into the right Invoiced Income budget, with overpayments, refunds and customer credit.
> - Open invoices, aging, sales tax collected, and sales reports to share with your board.
>
> Also new: **Events & Fundraisers**, reminders with steps, one organization logo for everything you print,
> emailed donation receipts, an FY Progress box with a projected year end, and the user guide built into the app
> (**?** on every screen). 2.2 and 2.3 brought a Reports catalog with quarterly and annual reports, year-end giving
> statements, selective restore and the ready-made demo; 2.0 added the optional
> [Payments module](#payments-and-check-printing-optional-payments-module-200).
> [User guide](docs/guide/README.md) · [Try the demo](docs/demo.md) · [Changelog](CHANGELOG.md)

## Why PennyWarden

A volunteer treasurer has to answer three questions at any time: *what did we plan, what actually happened, and
can we prove it?* PennyWarden is built around those three — **budgets**, **bank registers** and **documentation
that an auditor can follow** — and around the fact that treasurers change: everything a successor or an audit
committee needs is in the application, not in someone's spreadsheet.

## Core features

### Budgets by Fiscal Year

Plan income and expenses per Fiscal Year, with sub-budgets where you need detail. Every budget shows the plan,
the actual amounts per quarter and what remains. Budgets are approved and locked together with the Fiscal Year; changing
one afterwards means unlocking it with a stated reason, which is recorded.

<p align="center"><img src="docs/screenshots/readme/budgets.png" alt="Income and expense budgets with quarterly actuals and remaining amounts" width="820"></p>

### Bank registers

One continuous register per checking, savings or investment account. A transaction can be split across several
budgets, transfers between accounts are entered once, and cleared dates separate the **Current** balance (what the
bank has) from the **Available** balance (everything you have written or deposited), with the outstanding items that
make up the difference. Duplicate transactions and check numbers are caught, missing check numbers are listed for
review, and a mistake is voided — never silently deleted.

<p align="center"><img src="docs/screenshots/readme/register.png" alt="The register of a checking account with cleared dates, check numbers, running balance and attachment counts" width="820"></p>

### Audit-ready reports

Attach the invoice, receipt or deposit slip (PDF, PNG, JPEG) to each transaction. The **End of Year Audit Report**
is one printable PDF: the budgets, then every transaction followed directly by its own attachments, an optional
signature page, and — when it covers several bank accounts — a start and an end page per account with page counts,
so a reviewer can see that nothing is missing. A documentation review shows what still lacks a document before
anyone asks.

Since 2.2.0 reports and presentations can carry your organization's **branding**: its logo, a footer line and a
Material 3 color palette (ready-made or generated from your own two colors, checked for readable contrast).

<p align="center">
  <img src="docs/screenshots/readme/audit-report-cover.png" alt="Audit report: title page" width="270">
  <img src="docs/screenshots/readme/audit-report-account.png" alt="Audit report: start page of a bank account with its page range" width="270">
  <img src="docs/screenshots/readme/audit-report-transaction.png" alt="Audit report: a transaction with its attachment reproduced beneath it" width="270">
</p>

### Closing the year

A Fiscal Year is approved, worked in and closed. Closing checks that everything has cleared, that the audit
signoff is on file and that open review items are resolved, and stores a **Close report** with the year's
documents. A closed year can no longer be changed.

<p align="center"><img src="docs/screenshots/readme/fiscal-year.png" alt="A Fiscal Year with its budgets, closure readiness and documentation review" width="820"></p>

### Events & Fundraisers <sub>(optional module)</sub>

Follow an event or a fundraiser from the first poster to the last deposit: which budgets it uses, income and expenses, the net
result, a breakdown by offering (tickets, auction, food…), the cash float, a printable **cash count sheet** for the
people counting the cash box — and, since 2.1, a **stakeholder report** (PDF or Word) and a **slide deck** for the
committee, the same event **across years** with year-over-year comparisons, and a **Fiscal Year fundraising report**.

<p align="center">
  <img src="docs/screenshots/readme/fundraiser.png" alt="A fundraiser with income, expenses, net result, buckets and charts" width="600">
  <img src="docs/screenshots/readme/count-sheet-page.png" alt="The printable cash count sheet" width="270">
</p>

### Invoices <sub>(optional Invoices module, 2.4.0)</sub>

Bill members, families and customers for dues, rentals, merchandise or sponsorships. **Invoice Managers** keep a
**product catalog** (price, unit, category, sales tax group and the Invoiced Income budget the money goes to) and
build invoices from it, with discounts that print their reason and numbers that follow your own pattern and are never
reused. The **invoice PDF** is laid out once with a live preview (font, colors, logo, columns, an optional payment
stub); invoices are printed or **emailed** through your own mail server, one at a time or as a **batch**. A
**Register User** records the payment once, spread over the right budgets and the sales tax; one check can pay
several invoices, and an overpayment is refunded or kept as the customer's credit. **Reports → Invoices** has open
invoices, aging, customer statements, sales tax collected and the invoice register, and two sales reports with
presentations are made for the board and members. Separation of duties: the Budget Manager sets the budgets, the
Invoice Manager decides what is billed, the Register User receives the money.

<p align="center">
  <img src="docs/screenshots/readme/invoices.png" alt="The Invoices page: who does what, and a list of invoices with their customer, due date, status and total" width="420">
  <img src="docs/screenshots/readme/invoice.png" alt="An invoice: a membership and a taxable t-shirt, each with its budget, the sales tax and the total" width="420">
</p>

### Payments and check printing <sub>(optional Payments module, 2.0.0)</sub>

Print checks on printable check stock: the payee, the amount in numbers and in words (always calculated from the
transaction, with a protective fill), the date, a memo built from the transaction, and the signature. Each style is
set up once with a preview drawn to scale and test prints on plain paper; a single last check can be fed through
the manual feed. The number on the loaded check is confirmed before every print, spoiled checks are recorded as
VOID, and a record copy is attached to the transaction. **Payments** enter a bill and print its check in one go,
with an optional **cover letter** listing the invoices and a **#10 envelope**; **voucher checks** carry vendor and
office stubs, and styles can have **two signature lines** ([docs/check-printing.md](docs/check-printing.md)).

<p align="center">
  <img src="docs/screenshots/readme/payment.png" alt="New payment: the payee, two invoices and the check amount spelled out in words as it is typed" width="420">
  <img src="docs/screenshots/readme/check-print.png" alt="The print screen: a voucher check drawn to scale with the payee, the amount in words, the memo and the signature line" width="420">
</p>

### Donations <sub>(optional Donations module, 2.1.0)</sub>

Thank donors properly: mark a deposit's lines as donations and print a **donation receipt letter** for each donor.
It carries the acknowledgment details a donor needs (the organization and its EIN, the donor, the amount, the date
received and the goods-or-services statement), the date each gift was received, an optional write-up for the gift
(`{DETAILS}`), and the receipt number. **Preview** it before it is printed. A reprint is marked *Duplicate*, a
changed one *Corrected*, and every receipt is attached to its deposit. The organization's address, phone, email and
EIN are kept once, in its **organization profile**, and used by receipts, letters and envelopes (`{ORG.ADDRESS}`,
`{ORG.EIN}`…).

### Reminders

Personal reminders and reminders for the whole organization, shown on the dashboard and behind the bell until
someone resolves them. Organization reminders can **repeat** — reconcile the statements every month, file the
return every quarter, renew the insurance every year — so duties survive a change of treasurer. Since 2.4 a reminder
can carry **steps** to tick off before its objective, each with a contact (or whoever holds a position) and a link
to the report or page it needs.

<p align="center"><img src="docs/screenshots/readme/reminders.png" alt="Due reminders, two of them repeating" width="820"></p>

## Everything it does

| | |
|---|---|
| **Fiscal Years and budgets** | Hierarchical income and expense budgets, quarterly actuals, approval and lock, unlock with a reason, Fiscal Year close with a stored Close report |
| **Registers** | Checking, savings and investment accounts; split allocations; transfers; electronic payments; cleared dates and the bank (cleared) balance; void lifecycle; duplicate and check-number protection; missing-check review |
| **Documentation** | Attachments on transactions and on single allocations; typed Fiscal Year documents (approval, audit signoff); documentation review; "no attachment" with a stated reason |
| **Reports** | End of Year Audit PDF with signature page and account start/end pages; Fiscal Year Close report; Entity activity report with CSV export; Budget Review and Fiscal Year Planning Sheet; fundraiser stakeholder report (PDF, Word) and presentation; Fiscal Year fundraising report and presentation; cash count sheet |
| **Dashboard** | Bank balances, budget progress, items needing attention, charts; each user chooses and arranges their own sections; light and dark mode |
| **Events & Fundraisers** | Events or fundraisers (a Fundraiser needs an Income budget, an Event an Expense budget), budgets, offerings ("buckets") in categories, charge less a credit, contributor shown on reports, cash float, exclusions, documents, cancelled events, events spanning two Fiscal Years, series across years with earlier years entered by hand |
| **Payments module** | Check styles from presets, field layout with a scale preview, built-in fonts, amounts in words with protective fill, memo patterns, encrypted signatures with an amount limit, two signature lines, voucher checks with the check on top, in the middle or at the bottom, sheet and single-check feed, reprint and spoiled checks, record copies, per-user printer adjustment; payments, cover letters with optional fold marks, #10 envelopes, handwritten checks |
| **Invoices module** | Product catalog with units, categories, tax rates and tax groups, tax-exempt customers, custom fields; invoice numbering patterns; discounts with a printed reason; revisions and voids; invoice PDF template with live preview and payment stub; email through your own mail server; batch invoicing with a combined PDF; payments, one payment for several invoices, overpayment refunds and customer credit; overdue reminders; invoice reports and board-ready sales reports |
| **Donations module** | Donation lines marked on deposits, a receipt per donor with the required acknowledgment, date received per line, an optional `{DETAILS}` write-up, preview before printing, receipt numbers, Duplicate / Corrected reprints, void deposits, record copies |
| **Reminders** | Personal and organization reminders, show-before days, links to a Fiscal Year, budget or account, repeating organization reminders, steps with contacts and links to a report or page |
| **People and vendors** | Entities for organizations and individuals, a person's position (offered as the title when they sign); your own organization as an entity, chosen like any other (e.g. for cash collected at an event) |
| **Roles** | Administrator, Budget Manager, Budget User, Register User, Invoice Manager and read-only Auditor; administration is kept strictly apart from financial work |
| **Administration** | System/About in tabs: settings with their sources (editable on a server), the organization profile (name, address, phone, email, EIN, used as `{ORG.*}` in templates), optional modules, signed-in sessions, security overview, system health and diagnostics, maintenance mode, reinitialize with a safety backup |
| **Security** | Argon2id passwords, two-step verification (TOTP) with recovery codes, server-side sessions, CSRF protection, AES-256-GCM encrypted bank account numbers, an append-only audit log of every change that reads in plain words and exports to CSV and PDF |
| **Your data** | One folder on your machine; encrypted backups by hand or on a schedule, restore from inside the application or the server's command line; moves between Windows, Mac and Linux; upgrades never touch data or configuration |
| **Where it runs** | Single user on a Windows PC or a Mac (Apple Silicon); several users on a Linux or Windows server behind HTTPS, or in Docker |

<p align="center"><img src="docs/screenshots/readme/dashboard-dark.png" alt="The dashboard in dark mode" width="600"></p>

## Install

| | |
|---|---|
| **Mac with Apple Silicon (single user)** | Download `PennyWarden-<version>-macos-arm64.dmg` from the [latest release](https://github.com/kretherford0983/PennyWarden/releases/latest), drag PennyWarden to Applications and open it. First start: *System Settings → Privacy & Security → Open Anyway* — [step by step with pictures](docs/install-macos.md). |
| **Windows (single user)** | Download `PennyWarden-<version>-windows-x64.exe` from the [latest release](https://github.com/kretherford0983/PennyWarden/releases/latest) and double-click it. |
| **Linux server (multiple users)** | `curl -fsSL https://github.com/kretherford0983/PennyWarden/releases/latest/download/install.sh \| sudo bash` — installs or upgrades a systemd service; put an HTTPS reverse proxy in front of it. |
| **Windows server (multiple users)** | `install-windows-server.ps1` from the latest release (PowerShell as Administrator) installs or upgrades PennyWarden as a Windows service, with HTTPS through Caddy or behind a Cloudflare Tunnel — [Windows server guide](docs/install-windows-server.md). |

The first start shows the **Initialization Wizard**: a few short steps for the administrator account, the organization,
required documentation, optional modules and the backup reminder, saved together at the end. There are no default
credentials. Details, HTTPS, Docker and moving data between machines: [docs/deployment.md](docs/deployment.md).
Upgrades never touch your data or configuration: [docs/upgrade.md](docs/upgrade.md). **Make encrypted backups
regularly** (System/About → Backups → Backup / Restore) and keep them off the machine: [docs/backup-restore.md](docs/backup-restore.md).

PennyWarden is provided without warranty (see [License](#license)). It is a record-keeping tool, not accounting,
tax or legal advice.

## Documentation

**Using PennyWarden** — [the user guide](docs/guide/README.md) covers every area of the app as it works today, one task per page; it
is also built into the app (**Help** in the menu) and on [pennywarden.org](https://pennywarden.org/guide/). Payments
in depth: [docs/check-printing.md](docs/check-printing.md). The notes for earlier releases are in
[docs/archive/](docs/archive/).

**Running PennyWarden**
- [docs/deployment.md](docs/deployment.md) — local and server installation, HTTPS reverse proxy, Docker, data portability
- [docs/install-macos.md](docs/install-macos.md) — installing on a Mac, step by step with pictures (including *Open Anyway*)
- [docs/install-windows-server.md](docs/install-windows-server.md) — running PennyWarden as a server on Windows
- [docs/upgrade.md](docs/upgrade.md) — upgrading and rolling back; database changes per version
- [docs/backup-restore.md](docs/backup-restore.md) — encrypted backups, restore, disaster recovery
- [docs/configuration.md](docs/configuration.md) — settings, config file, environment variables, data layout
- [docs/security.md](docs/security.md) — security controls and dependency-vulnerability checks

**Developing PennyWarden**
- [docs/branching.md](docs/branching.md) — branches, builds, releases and versioning (`Breaking.Major.Minor`)
- [docs/product-site.md](docs/product-site.md) — the product page at pennywarden.org and the release data files
- [docs/implementation-notes.md](docs/implementation-notes.md) — design decisions, including every change request (§1a)
- [docs/ui-standards.md](docs/ui-standards.md) — UI standards every screen follows: form rows, control heights, action bars
- [CHANGELOG.md](CHANGELOG.md) — what changed in each version
- `scripts/demo_data.py`, `scripts/docs_data.py` and `scripts/readme_screenshots.mjs` — fill a new, empty installation
  with a made-up organization and retake the screenshots on this page and the website; `scripts/macos_install_mockups.mjs` redraws the
  illustrations of [docs/install-macos.md](docs/install-macos.md)
- [docs/test-data.md](docs/test-data.md) — the private test data set: a workflow-built, encrypted backup of a made-up
  organization for refreshing a test server (`scripts/demo_data.py --profile test`)

**Origin.** PennyWarden started as an implementation of the *Financial Management POC Agent-Agnostic Benchmark v1.1*.
The specification is kept unchanged in [`spec/`](spec/); [docs/acceptance-results.md](docs/acceptance-results.md),
[docs/benchmark-results.md](docs/benchmark-results.md) and [docs/manual-verification.md](docs/manual-verification.md)
record the results against that specification as of version 1.1 and are not updated for later versions. Until 1.6.5
the application was called *Financial Management POC* / *Freedger*, from 1.6.6 to 1.6.8 *Fundwarden*, and since
1.7.0 *PennyWarden*; the Python package (`fmpoc`), the database file and the `FM_*` settings keep the first internal
names. Upgrading an installation from before a rename: [docs/upgrade.md](docs/upgrade.md).

## Technology

| | |
|---|---|
| Frontend | React 18 + TypeScript (Vite build, served by FastAPI) |
| Backend | Python 3.11/3.12, FastAPI, SQLAlchemy 2, Alembic, SQLite |
| Tests | 230+ backend API tests (incl. security negative tests) and 31 Playwright E2E UI tests, run on every pull request; every package is smoke-tested before it is published |

## Build from source

```bash
python3 -m venv .venv && . .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r backend/requirements-dev.txt
npm --prefix frontend ci && npm --prefix frontend run build   # emits backend/fmpoc/static
cd backend && python -m fmpoc                          # local mode: http://127.0.0.1:8765, opens browser
```

Useful options: `--mode server --host 0.0.0.0 --port 8765 --data-dir DIR --no-browser` (see
[docs/configuration.md](docs/configuration.md)). Frontend development with hot reload: run the backend
(`python -m fmpoc --no-browser`) and `npm --prefix frontend run dev` (Vite proxies `/api` to port 8765).

### Tests

```bash
cd backend && python -m pytest                    # API tests incl. security negative tests
cd frontend && npx tsc --noEmit -p . && npm run build
cd frontend && FM_PYTHON=$(which python) npx playwright test                     # E2E vs source
cd frontend && FM_BUNDLE=../dist/pennywarden/pennywarden npx playwright test   # E2E vs package
bash scripts/security_check.sh                    # pip-audit + npm audit + security tests
```

### Packaging

| Artifact | Command | Notes |
|---|---|---|
| Linux x86-64 portable (servers, glibc ≥ 2.27) | `bash packaging/build_linux_portable.sh` | → `dist/PennyWarden-linux-x64-portable.tar.gz`; install with `sudo bash packaging/linux/install-server.sh <tarball>` |
| Linux x86-64 self-contained | `bash packaging/build_linux.sh` | PyInstaller onedir → `dist/PennyWarden-linux-x64.tar.gz` |
| Windows x86-64 portable folder | `bash packaging/build_windows_portable.sh` | Runs on any OS; relocatable CPython + win_amd64 wheels → `dist/PennyWarden-windows-x64.zip`; launch `PennyWarden.cmd` |
| Windows x86-64 one-file .exe | `pyinstaller --noconfirm --distpath dist packaging/pyinstaller/fmpoc-onefile.spec` | Build on Windows (CI: `windows-latest`) → `PennyWarden-<version>-windows-x64.exe` |
| macOS arm64 app + disk image | `bash packaging/build_macos.sh` | Build on a Mac with Apple Silicon (CI: `macos-15`) → `dist/PennyWarden.app`, `PennyWarden-<version>-macos-arm64.dmg` (ad hoc signed) |
| Windows x86-64 PyInstaller folder | `pwsh packaging/build_windows.ps1` | Build on Windows → `PennyWarden.exe` |
| Linux one-command install | `packaging/linux/install.sh` | Published with every release — see [docs/deployment.md](docs/deployment.md) |
| Docker (optional, server) | `docker build -f packaging/docker/Dockerfile -t pennywarden .` | plus `docker-compose.yml` with Caddy HTTPS |
| Docker from bundle (no registry needed) | `bash packaging/docker/build_bundle_image.sh` | image from the self-contained Linux bundle |

CI/CD (GitHub Actions, `.github/workflows/`): every pull request and feature branch runs the full test suite; merges
into `develop`, `test` and `main` build the packages; `test` publishes a pre-release `v<version>-test.<n>` and `main`
publishes the production release `v<version>`. See [docs/branching.md](docs/branching.md).

### Repository layout

```
backend/fmpoc/            FastAPI app (routers/, services/, security/, migrations/, static/ = built UI)
backend/tests/            pytest suite
frontend/src/             React + TypeScript UI;  frontend/e2e/  Playwright tests
packaging/                PyInstaller specs, Linux/Windows build scripts, installers, Docker
scripts/                  version, promotion and release checks, security_check.sh
spec/                     original benchmark specification (unchanged)
docs/                     user guides, operations and implementation documentation
```

## Issues and contributions

Bugs and enhancement requests: [GitHub issues](https://github.com/kretherford0983/PennyWarden/issues). Please do **not**
put real financial data, account numbers or backups in an issue.

## License

PennyWarden is free software: you can redistribute it and/or modify it under the terms of the
[GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0-only). If you run a modified version for other people
over a network, you must offer them its source code. Bundled third-party components keep their own licenses — see
[THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt) (regenerate with `python scripts/third_party_notices.py`; CI
checks it is current).
