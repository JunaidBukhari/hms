import fs from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { chromium } from '@playwright/test';

const rootDir = process.cwd();
const manifestPath = path.join(rootDir, 'tools', 'screenshots', 'pages.json');
const outputDir = path.join(rootDir, 'artifacts', 'screenshots');
const metadataPath = path.join(outputDir, 'manifest.json');

const baseUrl = (process.env.HMS_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
const username = process.env.HMS_SCREENSHOT_USER || 'admin';
const password = process.env.HMS_SCREENSHOT_PASSWORD || 'admin12345';

async function ensureServerReachable() {
  try {
    const response = await fetch(`${baseUrl}/login/`);
    if (!response.ok) {
      throw new Error(`Received status ${response.status}`);
    }
  } catch (error) {
    throw new Error(
      `Unable to reach ${baseUrl}. Start the Django server first, then rerun the screenshot command. ${error.message}`
    );
  }
}

async function login(page) {
  await page.goto(`${baseUrl}/login/`, { waitUntil: 'networkidle' });
  await page.fill('input[name="username"]', username);
  await page.fill('input[name="password"]', password);
  await Promise.all([
    page.waitForURL((url) => !url.pathname.endsWith('/login/'), { timeout: 15000 }),
    page.click('button[type="submit"]')
  ]);
}

async function loadManifest() {
  const raw = await fs.readFile(manifestPath, 'utf8');
  return JSON.parse(raw);
}

async function capturePages() {
  await ensureServerReachable();
  const pages = await loadManifest();
  await fs.mkdir(outputDir, { recursive: true });

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1200 },
    deviceScaleFactor: 1.25
  });
  const page = await context.newPage();

  await login(page);

  const manifest = [];
  for (const entry of pages) {
    const targetUrl = `${baseUrl}${entry.path}`;
    await page.goto(targetUrl, { waitUntil: 'networkidle' });
    await page.screenshot({
      path: path.join(outputDir, `${entry.slug}.png`),
      fullPage: true
    });
    manifest.push({
      ...entry,
      url: targetUrl,
      image: `artifacts/screenshots/${entry.slug}.png`
    });
  }

  await fs.writeFile(metadataPath, JSON.stringify(manifest, null, 2));
  await browser.close();

  console.log(`Saved ${manifest.length} screenshots to ${outputDir}`);
  console.log(`Wrote manifest to ${metadataPath}`);
}

capturePages().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
