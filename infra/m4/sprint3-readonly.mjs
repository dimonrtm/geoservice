// Run against a local, already prepared Sprint 3 instance.
import { chromium, expect, selectors } from "@playwright/test";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";

// Sample the rendered map so the smoke test can click the visible line at any viewport size.
async function findMapSymbolPixel(mapCanvas, symbolRgb) {
  const screenshotBase64 = (await mapCanvas.screenshot()).toString("base64");
  return mapCanvas.evaluate(
    async (_, { screenshotBase64, symbolRgb }) => {
      const screenshotImage = new Image();
      screenshotImage.src = `data:image/png;base64,${screenshotBase64}`;
      await screenshotImage.decode();
      const samplingCanvas = document.createElement("canvas");
      samplingCanvas.width = screenshotImage.width;
      samplingCanvas.height = screenshotImage.height;
      const samplingContext = samplingCanvas.getContext("2d");
      samplingContext.drawImage(screenshotImage, 0, 0);
      const rgbaChannels = samplingContext.getImageData(
        0,
        0,
        samplingCanvas.width,
        samplingCanvas.height,
      ).data;
      const matchingPixels = [];
      for (
        let pixelOffset = 0;
        pixelOffset < rgbaChannels.length;
        pixelOffset += 4
      ) {
        if (
          symbolRgb.every(
            (expectedChannel, channelIndex) =>
              Math.abs(
                expectedChannel - rgbaChannels[pixelOffset + channelIndex],
              ) <= 1,
          )
        ) {
          matchingPixels.push({
            x: (pixelOffset / 4) % samplingCanvas.width,
            y: Math.floor(pixelOffset / 4 / samplingCanvas.width),
          });
        }
      }
      return matchingPixels[Math.floor(matchingPixels.length / 2)] ?? null;
    },
    { screenshotBase64, symbolRgb },
  );
}

const frontendPort = Number(process.env.S3_FRONTEND_PORT ?? 15174);
if (!Number.isInteger(frontendPort) || frontendPort < 1 || frontendPort > 65535)
  throw new Error("Некорректный порт демо.");
const frontendOrigin = `http://127.0.0.1:${frontendPort}`;
selectors.setTestIdAttribute("data-test");
const browser = await chromium.launch({ headless: true });
const screenshotDir = process.env.S3_SCREENSHOTS;
if (screenshotDir) await mkdir(screenshotDir, { recursive: true });
try {
  for (const [userRole, email, password] of [
    ["editor", "alexey.editor@example.local", "alexey-editor-password"],
    ["reviewer", "marina.reviewer@example.local", "marina-reviewer-password"],
  ]) {
    const userBrowserContext = await browser.newContext({
      viewport: { width: 1280, height: 850 },
    });
    const page = await userBrowserContext.newPage();
    page.setDefaultTimeout(20000);
    const networkAndOrderWriteMethods = [];
    const pageErrorMessages = [];
    page.on("pageerror", (error) => pageErrorMessages.push(error.message));
    page.on("request", (request) => {
      if (
        /\/api\/v1\/(work-orders|official-network)/.test(
          new URL(request.url()).pathname,
        ) &&
        !["GET", "OPTIONS"].includes(request.method())
      )
        networkAndOrderWriteMethods.push(request.method());
    });
    await page.goto(frontendOrigin, { waitUntil: "domcontentloaded" });
    await page.getByLabel("Электронная почта").fill(email);
    await page.getByLabel("Пароль", { exact: true }).fill(password);
    await page.getByTestId("login-submit").click();
    await page.getByRole("button", { name: "Официальная сеть" }).click();
    const networkFeatureSelect = page.getByLabel("Объект сети");
    const l003Option = networkFeatureSelect.getByRole("option", {
      name: /^L-003/,
    });
    await expect(l003Option).toHaveCount(1);
    await page.reload({ waitUntil: "domcontentloaded" });
    await expect(l003Option).toHaveCount(1);
    await networkFeatureSelect.selectOption(
      await l003Option.getAttribute("value"),
    );
    await expect(page.getByTestId("connections")).toContainText("D-002");
    await expect(page.getByTestId("connections")).toContainText("D-003");
    await expect(page.getByText(/Цель по эскизу/)).toHaveCount(0);
    await expect(page.locator("[data-map-ready=true]")).toBeVisible({
      timeout: 20000,
    });
    const mapCanvas = page.locator(".maplibregl-canvas");
    const highlightedLinePixel = await findMapSymbolPixel(
      mapCanvas,
      [202, 89, 43],
    );
    expect(highlightedLinePixel, "Подсветка выбранной L-003").not.toBeNull();
    await networkFeatureSelect.selectOption("");
    await mapCanvas.click({
      position: { x: highlightedLinePixel.x, y: highlightedLinePixel.y + 5 },
    });
    await expect(networkFeatureSelect).toHaveValue(
      await l003Option.getAttribute("value"),
    );
    if (userRole === "editor") {
      if (screenshotDir)
        await page.screenshot({
          path: join(screenshotDir, "official-l-003.png"),
        });
      await page.getByRole("button", { name: "Мои наряды" }).click();
      await page
        .locator("button.workOrderButton")
        .filter({ hasText: "WO-001" })
        .click();
      await expect(
        page.getByText("Цель по эскизу · 65.525, 44.8215"),
      ).toBeVisible();
      await expect(page.locator("[data-map-ready=true]")).toBeVisible({
        timeout: 20000,
      });
      expect(
        await findMapSymbolPixel(mapCanvas, [0, 119, 102]),
        "Целевая точка на карте наряда",
      ).not.toBeNull();
      await page.getByRole("button", { name: "Открыть эскиз" }).click();
      const sketchImage = page.getByRole("img", { name: /Учебный эскиз/ });
      await expect(sketchImage).toBeVisible();
      await expect
        .poll(() =>
          sketchImage.evaluate((imageElement) => imageElement.naturalWidth),
        )
        .toBeGreaterThan(0);
      if (screenshotDir)
        await page.screenshot({
          path: join(screenshotDir, "assigned-wo-001.png"),
        });
      await page.reload({ waitUntil: "domcontentloaded" });
      await page
        .locator("button.workOrderButton")
        .filter({ hasText: "WO-001" })
        .click();
      await expect(page.getByTestId("workspace-status")).toHaveText("Назначен");
      await expect(
        page.getByRole("button", { name: "Начать", exact: true }),
      ).toBeEnabled();
    }
    expect(networkAndOrderWriteMethods).toEqual([]);
    expect(pageErrorMessages).toEqual([]);
    console.log(`${userRole}: просмотр пройден`);
    await userBrowserContext.close();
  }
} finally {
  await browser.close();
}
