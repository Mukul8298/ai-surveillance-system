// Run against an isolated, empty demo database. Never opens a webcam.
import { chromium } from "playwright-core";
import assert from "node:assert/strict";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 960 },
  });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const shot = async (name) => {
    await page.waitForTimeout(500);
    await page.screenshot({
      path: "../docs/screenshots/" + name + ".png",
      fullPage: true,
    });
  };
  const button = (name) => page.getByRole("button", { name, exact: true });
  const visit = async (name) => {
    await page.locator("nav a").filter({ hasText: name }).click();
    await page
      .locator("h1")
      .getByText(name, { exact: true })
      .or(page.locator("h1").filter({ hasText: name }))
      .first()
      .waitFor();
  };
  await page.goto("http://127.0.0.1:5173/");
  await button("Sign in").waitFor();
  await shot("login");
  await page.locator("[name=email]").fill(process.env.DEMO_EMAIL);
  await page.locator("[name=password]").fill(process.env.DEMO_PASSWORD);
  await button("Show password").click();
  await button("Hide password").click();
  await button("Sign in").click();
  await page.getByRole("heading", { name: "Dashboard" }).waitFor();
  await visit("Live monitoring");
  await button("Start monitoring").click();
  await page.locator(".feed img").waitFor({ timeout: 120000 });
  await page.waitForFunction(
    () => document.querySelector(".feed img")?.naturalWidth > 0,
  );
  await page.waitForTimeout(1600);
  await shot("monitor");
  await visit("Dashboard");
  await page.locator(".alert").first().waitFor();
  await shot("dashboard");
  await visit("Live monitoring");
  await button("Stop monitoring").click();
  await button("Start monitoring").waitFor();
  await visit("Alerts");
  await button("Mark reviewed").first().click();
  await page
    .getByText("reviewed", { exact: true })
    .filter({ visible: true })
    .first()
    .waitFor();
  await shot("alerts");
  await visit("Event history");
  await page.getByPlaceholder("Label or category").fill("person");
  await page.waitForFunction(
    () =>
      document.querySelector("tbody tr") &&
      [...document.querySelectorAll("tbody tr")].every((row) =>
        row.innerText.includes("person"),
      ),
  );
  const download = page.waitForEvent("download");
  await page.getByText("Export CSV").click();
  assert.equal((await download).suggestedFilename(), "events.csv");
  await button("Reset").click();
  await shot("events");
  for (const name of ["Analytics", "Cameras", "Settings"]) {
    await visit(name);
    await shot(name.toLowerCase());
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await button("Menu").click();
  await visit("Dashboard");
  await shot("mobile");
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await button("Menu").click();
  await button("Sign out").click();
  await button("Sign in").waitFor();
  assert.deepEqual(errors, []);
  console.log(
    "PASS login, all routes, real stream, stop, review, search, CSV, mobile width and logout",
  );
} finally {
  await browser.close();
}
