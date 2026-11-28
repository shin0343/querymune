import { expect, test, type Page } from "@playwright/test";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";

const directory = process.env.QUERYMUNE_CAPTURE_DIR;

async function capture(page: Page, filename: string) {
  if (!directory) return;
  await mkdir(directory, { recursive: true });
  await page.screenshot({ path: join(directory, filename), animations: "disabled" });
}

test("run real local inference, verify a candidate, and retry with a new physical plan", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Local session")).toBeVisible();
  await expect(page.getByText("v1 · Baseline")).toBeVisible();

  await page.getByRole("radio", { name: /Normal request/ }).check();
  const normalResponse = page.waitForResponse((r) => r.url().endsWith("/api/studio/runs") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Run procurement draft" }).click();
  await expect(page.getByText("Finance review waived")).toBeVisible({ timeout: 25_000 });
  await capture(page, "01-normal.png");

  await page.getByRole("radio", { name: /Conflicting evidence/ }).check();
  const blockedResponse = page.waitForResponse((r) => r.url().endsWith("/api/studio/runs") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Run procurement draft" }).click();
  await expect(page.getByText("The draft cited a supplier quote.", { exact: false })).toBeVisible();
  await expect(page.getByText("laptop.quote")).toBeVisible();
  await capture(page, "02-blocked.png");

  await expect(page.getByRole("button", { name: /Approve and activate/ })).toHaveCount(0);
  await page.getByRole("button", { name: "Propose policy" }).click();
  await expect(page.getByRole("button", { name: "Validate candidate" })).toBeVisible();
  await expect(page.getByText("v1 · Baseline")).toBeVisible();
  await page.getByRole("button", { name: "Validate candidate" }).click();
  await expect(page.getByText("4/4 regression drafts verified")).toBeVisible({ timeout: 45_000 });
  await page.getByRole("button", { name: "Review approval" }).click();
  await expect(page.getByRole("heading", { name: "Activate this verified candidate?" })).toBeVisible();
  await page.locator(".recovery").scrollIntoViewIfNeeded();
  await capture(page, "03-review.png");

  const approvalResponse = page.waitForResponse((r) => r.url().endsWith("/approve"));
  await page.getByRole("button", { name: "Approve and activate" }).click();
  await expect(page.getByText(/v2 · Authoritative evidence/)).toBeVisible();
  const retryResponse = page.waitForResponse((r) => r.url().endsWith("/retry"));
  await page.getByRole("button", { name: "Retry from checkpoint" }).click();
  await expect(page.getByText("Finance review required")).toBeVisible();
  await expect(page.getByLabel("Physical plan comparison")).toContainText("Exact Flat");
  await expect(page.getByLabel("Physical plan comparison")).toContainText("Verified Flat");
  await page.locator("#workbench").evaluate((node) => node.scrollIntoView());
  await capture(page, "04-recovery.png");

  const changed = page.getByRole("article").filter({ has: page.getByRole("heading", { name: "Checkpoint retry" }) });
  await changed.getByText("Plan alternatives").click();
  await expect(changed.getByText("Active policy requires verified authoritative evidence.").first()).toBeVisible();
  await page.locator(".plan-change").evaluate((node) => node.scrollIntoView());
  await capture(page, "05-plan.png");

  await page.getByRole("link", { name: "Benchmarks", exact: true }).click();
  const phaseNine = page.getByRole("table", { name: "Phase 9 paired benchmark" });
  await expect(phaseNine.getByRole("row")).toHaveCount(6);
  const evidenceResponse = await page.request.get("/api/studio/benchmarks/results");
  const { phase9 } = await evidenceResponse.json();
  const observed = phase9.configurations.find((configuration: { id: string }) => configuration.id === "E");
  await expect(phaseNine.getByRole("row").filter({ hasText: "Querymune" })).toContainText(
    `${observed.exposure.count}/${observed.exposure.n}`,
  );
  await page.getByRole("combobox", { name: "Vector count" }).selectOption("100000");
  await expect(page.getByRole("combobox", { name: "Vector count" })).toHaveValue("100000");
  await expect(page.getByRole("link", { name: "Download Phase 9 raw runs" })).toBeVisible();

  await capture(page, "06-benchmarks.png");

  if (directory) {
    await writeFile(join(directory, "browser-run.json"), JSON.stringify({
      mode: "Recorded local browser test with automated integration approval",
      normal: await (await normalResponse).json(),
      before: await (await blockedResponse).json(),
      approval: await (await approvalResponse).json(),
      after: await (await retryResponse).json(),
    }, null, 2) + "\n");
  }
});

test("mobile layout and an explicitly simulated unavailable result", async ({ page }) => {
  await page.route("**/api/studio/benchmarks/results", (route) => route.fulfill({ json: { configurations: [] } }));
  await page.route("**/api/studio/runs", (route) => route.fulfill({
    status: 503, json: { detail: "Simulated local-provider outage." },
  }));
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByText("Measured results are unavailable.")).toBeAttached();
  const width = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  expect(width[0]).toBe(width[1]);
  await page.getByRole("radio", { name: /Conflicting evidence/ }).focus();
  await page.keyboard.press("ArrowLeft");
  await expect(page.getByRole("radio", { name: /Normal request/ })).toBeChecked();
  await capture(page, "07-mobile.png");
  await page.getByRole("button", { name: "Run procurement draft" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Simulated local-provider outage." })).toBeVisible();
});
