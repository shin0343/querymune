import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  fullyParallel: false,
  workers: 1,
  timeout: 90_000,
  use: {
    baseURL: process.env.QUERYMUNE_WEB_ORIGIN ?? "http://127.0.0.1:3000",
    viewport: { width: 1440, height: 900 },
    reducedMotion: "reduce",
    launchOptions: { executablePath: process.env.QUERYMUNE_CHROMIUM_PATH },
    trace: "retain-on-failure",
    video: process.env.QUERYMUNE_RECORD_VIDEO === "1" ? "on" : "off",
  },
});
