// Takes every picture in docs/screenshots/readme (used by README.md and the website, pennywarden.org) from the
// made-up demo organization - never real data. 2.7.0 (#688): brought up to date with the demo's users and pages, and it
// now also takes the Invoices pictures and the website's "What's new" ones (formerly scripts/site_screenshots.mjs, now removed).
//
//   1. Start a NEW, empty PennyWarden:
//        cd backend && python -m fmpoc --no-browser --port 8801 --data-dir /tmp/pennywarden-demo
//   2. python scripts/demo_data.py http://127.0.0.1:8801
//   3. python scripts/docs_data.py http://127.0.0.1:8801            (the Invoices module and its demo invoices)
//   4. node scripts/readme_screenshots.mjs http://127.0.0.1:8801     (needs `npm --prefix frontend ci`; pdftoppm for the
//                                                                     report pages; PW_CHROME=/path/to/chrome optional)
//
// Each picture is taken as the demo user who would see that page (demo-budget, demo-register, demo-invoices,
// demo-admin). A picture that fails is reported and the others still taken; the script then exits with an error.
// The setup picture on the website is the user guide's (scripts/docs_setup_screenshots.mjs). Run it before each
// feature release (docs/branching.md).
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(ROOT, "frontend", "package.json"));
const { chromium } = require("@playwright/test");
const BASE = (process.argv[2] || "http://127.0.0.1:8801").replace(/\/$/, "");
const OUT = join(ROOT, "docs", "screenshots", "readme");
const PASSWORD = "Demo-PennyWarden-2026";
const W = 1360;
mkdirSync(OUT, { recursive: true });
const TMP = mkdtempSync(join(tmpdir(), "pennywarden-shots-"));
const failed = [];

const launch = process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME, args: ["--no-sandbox", "--disable-gpu"] } : {};
const browser = await chromium.launch(launch);
const ctx = await browser.newContext({ viewport: { width: W, height: 850 }, baseURL: BASE, colorScheme: "light" });
const page = await ctx.newPage();
page.setDefaultTimeout(30_000);           // a step that can't find what it needs fails instead of waiting forever
const nav = page.getByRole("navigation", { name: "Main navigation" });
const settle = async () => {
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(900); // charts animate in
  await page.locator(":focus").evaluate((el) => el.blur()).catch(() => undefined);
};
// The page scrolls inside the application shell, so a taller window is used instead of a "full page" capture.
const shot = async (name, height = 850, width = W) => {
  await page.setViewportSize({ width, height });
  await settle();
  await page.screenshot({ path: join(OUT, `${name}.png`) });
  await page.setViewportSize({ width: W, height: 850 });
  console.log("wrote", name);
};
/** Just one element (a dialog, a card), without the page behind it, cropped to at most `max` px high. */
const part = async (locator, name, max = 900, width = W) => {
  await page.setViewportSize({ width, height: 1400 });
  await locator.first().scrollIntoViewIfNeeded();
  await settle();
  const box = await locator.first().boundingBox();
  if (!box) throw new Error(`nothing to capture for ${name}`);
  await page.screenshot({ path: join(OUT, `${name}.png`), clip: { x: box.x, y: box.y, width: box.width, height: Math.min(box.height, max) } });
  await page.setViewportSize({ width: W, height: 850 });
  console.log("wrote", name);
};
const step = async (name, fn) => {
  try { await fn(); } catch (e) { failed.push(name); console.error("FAILED", name, String(e).split("\n")[0]); }
};
const go = async (link) => { await nav.getByRole("link", { name: link, exact: true }).click(); await settle(); };
const signIn = async (user) => {
  await ctx.clearCookies();
  await page.goto("/");
  await page.getByLabel("Username").fill(user);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in" }).click();
  await nav.waitFor();
  await settle();
};
const close = async () => { await page.keyboard.press("Escape"); await page.waitForTimeout(300); };

// ---- Budget Manager: the dashboard, budgets, the Fiscal Year, events, reminders, reports
await signIn("demo-budget");
await step("dashboard", () => shot("dashboard", 1610));
await step("budgets", async () => { await go("Budgets"); await shot("budgets"); });
await step("fiscal-year", async () => {
  await go("Fiscal Years");
  await page.getByRole("link", { name: /^(FY)?\d{4}/ }).first().click();
  await shot("fiscal-year", 1300);
});
await step("fundraiser", async () => {
  await go("Events");
  await page.getByRole("link", { name: /Spring Concert/ }).first().click();
  await shot("fundraiser", 1300);
});
await step("reminders", async () => { await page.goto("/notifications"); await shot("reminders"); });
await step("reminder-repeat", async () => {
  await page.getByRole("button", { name: "New reminder" }).click();
  const dlg = page.getByRole("dialog", { name: "New reminder" });
  await dlg.getByRole("combobox").first().selectOption("ORGANIZATION");
  await dlg.getByLabel("Reminder", { exact: true }).fill("Send the monthly treasurer's report");
  await dlg.getByRole("combobox", { name: "Repeat", exact: true }).selectOption("yes");
  await shot("reminder-repeat");
  await close();
});
// the website's "What's new" (2.7.0): the Scheduled list, narrow so it reads at half the page's width
await step("whats-new-reminders", async () => {
  await page.goto("/notifications");
  await page.getByRole("tab", { name: "Scheduled" }).click();
  await page.setViewportSize({ width: 860, height: 1400 });
  await settle();
  const box = await page.locator("main").first().boundingBox();
  const last = await page.getByTestId("reminder").last().boundingBox();
  await page.screenshot({ path: join(OUT, "whats-new-reminders.png"), clip: { x: box.x, y: box.y, width: box.width, height: last.y + last.height + 16 - box.y } });
  await page.setViewportSize({ width: W, height: 850 });
  console.log("wrote whats-new-reminders");
});
await step("whats-new-repeat", async () => {     // the new repeat patterns, down to the weekdays-only box
  await page.getByRole("button", { name: "New reminder" }).click();
  const dlg = page.getByRole("dialog", { name: "New reminder" });
  await dlg.getByRole("combobox").first().selectOption("ORGANIZATION");
  await dlg.getByLabel("Reminder", { exact: true }).fill("Board packet to the secretary");
  await dlg.getByRole("combobox", { name: "Repeat", exact: true }).selectOption("yes");
  await dlg.getByRole("combobox", { name: "Pattern" }).selectOption("NTH_WEEKDAY");
  await dlg.getByRole("combobox", { name: "Week" }).selectOption("4");
  await dlg.getByRole("combobox", { name: "Day", exact: true }).selectOption("4");
  await dlg.getByRole("combobox", { name: "Ends" }).selectOption("count");
  await dlg.getByRole("spinbutton", { name: "Times" }).fill("12");
  await dlg.getByLabel(/Weekdays only/).check();
  await page.setViewportSize({ width: 1280, height: 1400 });
  await settle();
  const box = await dlg.boundingBox();
  const end = await dlg.getByLabel(/Weekdays only/).boundingBox();
  await page.screenshot({ path: join(OUT, "whats-new-repeat.png"), clip: { x: box.x, y: box.y, width: box.width, height: end.y + end.height + 14 - box.y } });
  await page.setViewportSize({ width: W, height: 850 });
  console.log("wrote whats-new-repeat");
  await close();
});
await step("reports", async () => { await go("Reports"); await shot("reports"); });
await step("dashboard-dark", async () => {
  await go("Dashboard");
  await page.getByRole("button", { name: "Switch to dark mode" }).click();
  await shot("dashboard-dark", 1610);
  await page.getByRole("button", { name: "Switch to light mode" }).click();
});

// ---- Register User: the register, and a bill entered once then its check on the print screen (nothing printed)
await signIn("demo-register");
await step("register", async () => { await go("Register"); await shot("register"); });
await step("payment", async () => {
  await go("Payments");
  await page.getByRole("button", { name: "New payment" }).click();
  const pay = page.getByRole("dialog", { name: /^New payment – / });
  await pay.getByRole("combobox", { name: "Payee (entity)" }).fill("Harmony Music");
  await page.getByRole("option", { name: /Harmony Music Supply/ }).click();
  await pay.getByRole("button", { name: "More than one invoice" }).click();
  const repairs = await pay.getByLabel("Allocation 1 Budget").locator("option", { hasText: "5000" }).first().getAttribute("value");
  for (const [i, inv, desc, amt] of [[1, "H-2516", "Sousaphone dent repair", "385.00"], [2, "H-2521", "Reeds, valve oil, mouthpieces", "142.80"]]) {
    await pay.getByLabel(`Allocation ${i} Budget`).selectOption(repairs);
    await pay.getByLabel(`Allocation ${i} Amount`).fill(amt);
    await pay.locator(".alloc").nth(i - 1).getByLabel("Invoice #").fill(inv);
    await pay.locator(".alloc").nth(i - 1).getByLabel("Description").fill(desc);
  }
  await pay.getByLabel("Check #").fill("1068");
  await page.evaluate(() => document.activeElement?.blur());
  await pay.getByTestId("amount-preview").getByText(/FIVE HUNDRED TWENTY-SEVEN/).waitFor();
  await part(pay, "payment", 892);
  await pay.getByRole("button", { name: "Save and print check" }).click();
  const prt = page.getByRole("dialog", { name: /^Print check – transaction #\d+$/ });
  await prt.getByRole("img", { name: "Check preview drawn to scale" }).waitFor();
  await part(prt, "check-print", 760);
  await prt.getByRole("button", { name: "Close" }).first().click();
});

// ---- Invoice Manager: the invoice list and a draft invoice (docs_data.py's)
await signIn("demo-invoices");
await step("invoices", async () => { await go("Invoices"); await shot("invoices", 590, 1280); });
await step("invoice", async () => {
  await page.getByRole("link", { name: /INV-\d{4}-0003/ }).first().click();
  await shot("invoice", 460, 1280);
});

// ---- Administrator: Required documentation (the website's "What's new", 2.7.0)
await signIn("demo-admin");
await step("whats-new-required-docs", async () => {
  await page.goto("/about/general");
  await part(page.getByTestId("required-docs"), "whats-new-required-docs", 900, 1280);
});

// ---- sample PDFs -> page images (as the Budget Manager)
await signIn("demo-budget");
const pdf = async (url, name, pages) => {
  const r = await ctx.request.get(url);
  if (!r.ok()) throw new Error(`${url} -> ${r.status()}`);
  const file = join(TMP, `${name}.pdf`);
  writeFileSync(file, await r.body());
  for (const [label, n] of Object.entries(pages)) {
    execFileSync("pdftoppm", ["-r", "110", "-f", String(n), "-l", String(n), "-singlefile", "-png", file, join(OUT, `${name}-${label}`)]);
  }
  console.log("wrote", name);
};
await step("audit-report", async () => {
  const fy = (await (await ctx.request.get("/api/fiscal-years")).json())[0].id;
  await pdf(`/api/reports/audit?fiscal_year_id=${fy}&signature_page=true&include_toc=false`, "audit-report",
            { cover: 1, review: 2, budgets: 3, account: 4, transaction: 5 });
});
await step("count-sheet", async () => {
  const fr = await (await ctx.request.get("/api/fundraisers")).json();
  const id = (fr.items || fr).find((f) => /Spring Concert/.test(f.name))?.id ?? (fr.items || fr)[0].id;
  await pdf(`/api/fundraisers/${id}/count-sheet`, "count-sheet", { page: 1 });
});
await browser.close();
if (failed.length) { console.error(`\n${failed.length} picture(s) failed: ${failed.join(", ")}`); process.exit(1); }
console.log("done");
