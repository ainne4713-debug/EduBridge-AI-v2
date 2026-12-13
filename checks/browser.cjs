const { chromium } = require("playwright-core"),
  fs = require("fs");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    headless: true,
    args: ["--disable-gpu", "--disable-background-networking"],
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 960 },
    });
    const assert = require("node:assert/strict");
    fs.mkdirSync("artifacts", { recursive: true });
    const errors = [];
    const log = (...x) => console.log(...x);
    page.on("pageerror", (e) => errors.push(e.message));
    const snap = (name) =>
      page.screenshot({ path: "artifacts/" + name + ".png", fullPage: true });
    page.on("response", async (r) => {
      if (r.status() >= 400) errors.push(r.status() + " " + r.url());
      if (r.url().endsWith("/studio/ask"))
        fs.writeFileSync(
          "artifacts/answer.json",
          JSON.stringify(await r.json(), null, 2),
        );
    });
    async function visit(path) {
      await page.goto("http://127.0.0.1:3036/" + path);
      await page.waitForLoadState("networkidle");
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        path + " overflow",
      );
      log(
        path || "home",
        await page.evaluate(() => [
          innerWidth,
          document.documentElement.scrollWidth,
          document.querySelector("main")?.innerText.slice(0, 55),
        ]),
      );
    }
    await visit("");
    await snap("home");
    await visit("lab/");
    await page.locator("svg[aria-label=二次函數圖形]").waitFor();
    await snap("lab");
    await page.getByRole("button", { name: "2 個" }).click();
    await page.getByText(/答對了/).waitFor({ timeout: 6000 });
    await page.getByText("查詢教材").click();
    await page.locator("article").waitFor({ timeout: 190000 });
    await page.locator("article details").first().click();
    await page
      .getByText(/Q2.*判別式與實根/)
      .first()
      .waitFor();
    await snap("answer");
    await page.locator("input[type=range]").first().press("ArrowLeft");
    await page.getByText(/圖形變成直線/).waitFor();
    await page.getByText("還原係數").click();
    await visit("math/");
    await page.locator("textarea").fill("解方程式 x^2 - 5*x + 6 = 0");
    await page.getByText("送出分析").click();
    await page.getByText(/答案已驗證/).waitFor();
    await snap("math");
    log(await page.locator("main").innerText());
    await visit("assessment/");
    await page.getByText("開始測驗").click();
    for (let i = 0; i < 30; i++) {
      await page
        .locator(".eb-scale button")
        .nth(i % 5)
        .click({ timeout: 4000 });
      await page.locator(".eb-next").click({ timeout: 4000 });
    }
    await page.getByText("RIASEC 測驗結果").waitFor();
    await snap("assessment");
    log("assessment", (await page.locator("main").innerText()).slice(0, 80));
    await page.setViewportSize({ width: 390, height: 844 });
    for (let path of [
      "",
      "lab/",
      "profile/",
      "history/",
      "activities/",
      "resources/",
      "assessment/",
      "status/",
      "math/",
    ]) {
      await visit(path);
      await snap("phone-" + (path.split("/")[0] || "home"));
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
