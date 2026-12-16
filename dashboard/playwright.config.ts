import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://127.0.0.1:3100",
    trace: "off",
    // optional: point to a preinstalled Chromium (e.g. CHROMIUM_PATH=/opt/pw-browsers/chromium)
    launchOptions: process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {},
  },
  webServer: { command: "npx next start -p 3100", url: "http://127.0.0.1:3100", reuseExistingServer: true, timeout: 60_000 },
});
