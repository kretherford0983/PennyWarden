// 2.7.0 (#683): takes the user guide's pictures of the setup stages (docs/guide/img/setup-*.png). Run it on a NEW,
// empty PennyWarden, before scripts/demo_data.py: it fills every stage with made-up data and stops before Initialize,
// so nothing is saved and demo_data.py can set up the demo organization afterwards.
//
//   1. cd backend && python -m fmpoc --no-browser --port 8801 --data-dir /tmp/pennywarden-docs
//   2. node scripts/docs_setup_screenshots.mjs http://127.0.0.1:8801        (needs `npm --prefix frontend ci`)
//   3. then, as before: demo_data.py, docs_data.py, docs_screenshots.mjs
import { mkdirSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { deflateSync } from "node:zlib";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(ROOT, "frontend", "package.json"));
const { chromium } = require("@playwright/test");
const BASE = (process.argv[2] || "http://127.0.0.1:8801").replace(/\/$/, "");
const OUT = join(ROOT, "docs", "guide", "img");
const W = 1280;
mkdirSync(OUT, { recursive: true });

/** A small made-up logo (a teal rounded square with a lighter stripe), written as a PNG without any library. */
function demoLogo() {
  const w = 160, h = 64, raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (w * 4 + 1)] = 0;
    for (let x = 0; x < w; x++) {
      const i = y * (w * 4 + 1) + 1 + x * 4, inside = x > 4 && x < 60 && y > 4 && y < 60, stripe = inside && y > 26 && y < 38;
      const [r, g, b, a] = stripe ? [157, 225, 203, 255] : inside ? [15, 110, 86, 255] : x > 70 && y > 22 && y < 42 ? [68, 68, 68, 255] : [0, 0, 0, 0];
      raw[i] = r; raw[i + 1] = g; raw[i + 2] = b; raw[i + 3] = a;
    }
  }
  const crcT = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = (buf) => { let c = 0xffffffff; for (const b of buf) c = crcT[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const chunk = (type, data) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const td = Buffer.concat([Buffer.from(type), data]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td));
    return Buffer.concat([len, td, c]);
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  const png = Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
  const f = join(mkdtempSync(join(tmpdir(), "pw-logo-")), "lakeside-logo.png");
  writeFileSync(f, png);
  return f;
}

const launch = process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME, args: ["--no-sandbox", "--disable-gpu"] } : {};
const browser = await chromium.launch(launch);
const page = await (await browser.newContext({ viewport: { width: W, height: 900 }, baseURL: BASE, colorScheme: "light" })).newPage();
const shot = async (name, height = 900) => {
  await page.setViewportSize({ width: W, height });
  await page.waitForLoadState("networkidle"); await page.waitForTimeout(500);
  await page.locator(":focus").evaluate((el) => el.blur()).catch(() => undefined);
  await page.locator(".dialog, [role=dialog]").first().count()
    ? await page.getByRole("dialog").screenshot({ path: join(OUT, `${name}.png`) })
    : await page.locator("form.card").first().screenshot({ path: join(OUT, `${name}.png`) });   // the stage's card only
  console.log("wrote", name);
};
const next = () => page.getByRole("button", { name: "Next" }).click();

await page.goto("/");
await page.getByRole("heading", { name: "Welcome to PennyWarden" }).waitFor();
await shot("setup-welcome", 700);
await next();
await page.getByLabel("First name").fill("Jordan");
await page.getByLabel("Last name").fill("Rivera");
await page.getByLabel("Username").fill("jrivera");
await page.getByLabel("Email address").fill("jordan@lakeside-community.example");
await page.getByLabel("Password", { exact: true }).fill("Example-Setup-Pass-2027");
await page.getByLabel("Password confirmation").fill("Example-Setup-Pass-2027");
await shot("setup-administrator", 1000);
await next();
await page.getByLabel("Organization name").fill("Lakeside Community Association");
await page.getByLabel("Address line 1").fill("100 Shoreline Drive");
await page.getByLabel("City").fill("Lakeside");
await page.getByLabel("State / region").fill("WI");
await page.getByLabel("Postal code").fill("53000");
await page.getByLabel("Phone").fill("608-555-0142");
await page.getByLabel("Organization email").fill("treasurer@lakeside-community.example");
await page.getByLabel("EIN").fill("12-3456789");
await page.getByTestId("setup-logo").setInputFiles(demoLogo());
await page.getByAltText("The chosen logo").waitFor();
await shot("setup-organization", 1250);
await next();
await shot("setup-required-documentation", 1000);
await page.getByLabel("Uncleared Transactions").click();
await page.getByRole("dialog").waitFor();
await shot("setup-allow-uncleared", 900);
await page.getByRole("button", { name: "Keep it required" }).click();
await next();
await page.getByLabel(/Events & Fundraisers module/).check();
await page.getByLabel(/Donations module/).check();
await shot("setup-modules", 900);
await next();
await shot("setup-backups", 700);
await next();
await page.getByTestId("setup-review").waitFor();
await shot("setup-review", 900);
await browser.close();
console.log("done - nothing was saved (Initialize was not chosen)");
