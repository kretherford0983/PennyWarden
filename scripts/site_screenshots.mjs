// 2.7.0: the product page's "What's new" pictures (docs/screenshots/readme/whats-new-*.png), from the made-up demo
// organization (never real data).
//
//   1. cd backend && python -m fmpoc --no-browser --port 8801 --data-dir /tmp/pennywarden-site
//   2. python scripts/demo_data.py http://127.0.0.1:8801
//   3. node scripts/site_screenshots.mjs http://127.0.0.1:8801        (needs `npm --prefix frontend ci`)
//
// The setup picture is the user guide's (docs/guide/img/setup-review.png, scripts/docs_setup_screenshots.mjs);
// scripts/build_site.sh copies it in.
import { mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(ROOT, "frontend", "package.json"));
const { chromium } = require("@playwright/test");
const BASE = (process.argv[2] || "http://127.0.0.1:8801").replace(/\/$/, "");
const OUT = join(ROOT, "docs", "screenshots", "readme");
const PASSWORD = "Demo-PennyWarden-2026";
mkdirSync(OUT, { recursive: true });

const launch = process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME, args: ["--no-sandbox", "--disable-gpu"] } : {};
const browser = await chromium.launch(launch);
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, baseURL: BASE, colorScheme: "light" });
const page = await ctx.newPage();
const nav = page.getByRole("navigation", { name: "Main navigation" });
const settle = async () => { await page.waitForLoadState("networkidle"); await page.waitForTimeout(700); };
const part = async (locator, name) => {
  await settle();
  await page.locator(":focus").evaluate((el) => el.blur()).catch(() => undefined);
  await locator.first().screenshot({ path: join(OUT, `${name}.png`) });
  console.log("wrote", name);
};
const signIn = async (user) => {
  await ctx.clearCookies();
  await page.goto("/");
  await page.getByLabel("Username").fill(user);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in" }).click();
  await nav.waitFor();
  await settle();
};

// Reminders for a team: patterns in words, a reminder for one role, a web link
await signIn("demo-budget");
await page.goto("/notifications");
await settle();
await page.getByRole("tab", { name: "Scheduled" }).click();   // what's coming, each pattern said in words
await settle();
await page.setViewportSize({ width: 860, height: 1400 });   // narrow, so it reads at half the page's width
await settle();
await page.locator(":focus").evaluate((el) => el.blur()).catch(() => undefined);
{
  const box = await page.locator("main").first().boundingBox();
  const last = await page.getByTestId("reminder").last().boundingBox();
  await page.screenshot({ path: join(OUT, "whats-new-reminders.png"), clip: { x: box.x, y: box.y, width: box.width, height: last.y + last.height + 16 - box.y } });
  console.log("wrote whats-new-reminders");
}
await page.setViewportSize({ width: 1280, height: 900 });

// The new repeat patterns in the reminder form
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
{   // the dialog down to the weekdays-only box (the rest is unchanged)
  const box = await dlg.boundingBox();
  const end = await dlg.getByLabel(/Weekdays only/).boundingBox();
  await page.screenshot({ path: join(OUT, "whats-new-repeat.png"), clip: { x: box.x, y: box.y, width: box.width, height: end.y + end.height + 14 - box.y } });
  console.log("wrote whats-new-repeat");
}
await page.keyboard.press("Escape");
await page.setViewportSize({ width: 1280, height: 900 });

// Required documentation (System/About -> General)
await signIn("demo-admin");
await page.goto("/about/general");
await part(page.getByTestId("required-docs"), "whats-new-required-docs");

await browser.close();
console.log("done");
