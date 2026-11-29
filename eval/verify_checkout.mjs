// Browser acceptance check for fixture F. Exit 0 = pass, 1 = fail, 3 = browser unavailable.
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch {
  console.log('playwright is not installed');
  process.exit(3);
}

const file = process.argv[2];
let browser;
try {
  browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
} catch (error) {
  console.log(`browser could not launch: ${error.message.split('\n')[0]}`);
  process.exit(3);
}

const failures = [];
const expect = (ok, message) => { if (!ok) failures.push(message); };
try {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(pathToFileURL(file).href);

  await page.focus('#continue');
  await page.click('#continue');
  expect(await page.isVisible('#email-error'), 'error not visible after empty submit');
  expect(await page.evaluate(() => document.activeElement?.id) === 'email', 'focus did not move to #email');

  await page.fill('#email', 'shopper@example.com');
  await page.click('#continue');
  expect(!(await page.isVisible('#email-error')), 'error still visible after valid submit');
  expect((await page.textContent('#status'))?.trim() === 'Ready', 'status text is not "Ready"');
  expect(errors.length === 0, `page errors: ${errors.join('; ')}`);
} finally {
  await browser.close();
}
if (failures.length) {
  console.log(failures.join('\n'));
  process.exit(1);
}
console.log('ok');
