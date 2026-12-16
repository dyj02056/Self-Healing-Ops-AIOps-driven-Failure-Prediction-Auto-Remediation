import { test, expect } from "@playwright/test";

test("renders KPIs, flow and all domains", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Self-Healing Ops" })).toBeVisible();
  await expect(page.getByText("자동 복구", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("9/9")).toBeVisible();
  await expect(page.getByRole("list", { name: "처리 흐름" }).getByRole("listitem")).toHaveCount(5);
  for (const d of ["네트워크", "서버", "쿠버네티스", "보안", "AI"]) await expect(page.locator(".domain", { hasText: d }).first()).toBeVisible();
});

test("selecting an incident updates chart, command and RCA", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("inc-security_ssh_bruteforce").click();
  const d = page.getByTestId("detail");
  await expect(d.getByRole("heading", { name: /SSH 무차별 대입/ })).toBeVisible();
  await expect(d.locator("pre").first()).toContainText("block_ip.yml");
  await expect(d.locator("pre").nth(1)).toContainText("nft add element inet filter blocklist { 45.148.10.12 timeout 1h }");
  await expect(d.getByRole("img", { name: /차트/ })).toBeVisible();
  await expect(d.getByText("규칙 기반")).toBeVisible();
});

test("api returns incidents without heavy series", async ({ request }) => {
  const r = await request.get("/api/incidents");
  expect(r.ok()).toBe(true);
  const j = await r.json();
  expect(j.source).toBe("static");
  expect(j.incidents).toHaveLength(9);
  expect(j.incidents[0].series).toBeUndefined();
});

test("mobile viewport has no horizontal overflow", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto("/");
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(over).toBeLessThanOrEqual(1);
});

test("LLM re-analysis button shows a clear error when no key is configured", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("rca-btn").click();
  await expect(page.getByRole("alert").filter({ hasText: /LLM/ })).toContainText(/LLM_API_KEY|LLM 호출 실패/);
});
