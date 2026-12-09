import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  timeout: 45000,
  workers: process.env.CI ? 1 : undefined,
  use: { baseURL: "http://127.0.0.1:3187", channel: "chrome" },
  webServer: {
    command: process.env.CI
      ? "python -m http.server 3187 --bind 127.0.0.1 --directory out"
      : "npm run dev -- --hostname 127.0.0.1 --port 3187",
    url: "http://127.0.0.1:3187",
    reuseExistingServer: !process.env.CI,
    timeout: 120000,
  },
});
