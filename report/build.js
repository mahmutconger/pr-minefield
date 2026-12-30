// usage: node report/build.js   (needs Playwright with Chromium)
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + path.join(__dirname, "rapor.html"));
  await page.pdf({ path: path.join(__dirname, "rapor.pdf"), preferCSSPageSize: true, printBackground: true });
  await browser.close();
})();
