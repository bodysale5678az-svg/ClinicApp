// Captures the screenshots the documentation points at.
// Usage:  node tools/capture-docs.mjs <email> <password>
// Requires the app on http://localhost:5177 and Playwright.
// Uses the installed Chrome channel first, so no 150 MB browser download is needed.

import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const [, , email, password] = process.argv;
if (!email || !password) {
  console.error('usage: node tools/capture-docs.mjs <email> <password>');
  process.exit(2);
}

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'docs', 'agile', 'screenshots');
const base = 'http://localhost:5177';

const sizes = [
  { tag: '1366', viewport: { width: 1366, height: 768 } },
  { tag: '360', viewport: { width: 360, height: 800 } },
];

await mkdir(out, { recursive: true });

let browser;
try {
  browser = await chromium.launch({ channel: 'chrome' });
} catch {
  browser = await chromium.launch();
}

for (const { tag, viewport } of sizes) {
  const context = await browser.newContext({ viewport, locale: 'ar-EG' });
  const page = await context.newPage();

  await page.goto(`${base}/Account/Login`, { waitUntil: 'networkidle' });
  await page.screenshot({ path: join(out, `s1-login-${tag}.png`) });

  await page.fill('#email', email);
  await page.fill('#password', password);
  await Promise.all([page.waitForLoadState('networkidle'), page.click('button[type="submit"]')]);

  const pages = [
    ['s1-dashboard', '/'],
    ['s1-appointments', '/Appointments'],
    ['s1-booking-form', '/Appointments/Create'],
    ['s2-doctors', '/Doctor'],
    ['s2-specializations', '/Specialization'],
    ['s2-patients', '/Patient'],
    ['s3-admin', '/Admin'],
  ];

  for (const [name, path] of pages) {
    const response = await page.goto(base + path, { waitUntil: 'networkidle' });
    await page.screenshot({ path: join(out, `${name}-${tag}.png`), fullPage: true });
    console.log(`${name}-${tag}.png  ${response?.status()}  ${page.url()}`);
  }

  await context.close();
}

await browser.close();
console.log(`saved to ${out}`);
