import { defineConfig, devices } from '@playwright/test';
const all = !!process.env.ALL_BROWSERS, exe = process.env.CHROME_PATH;
export default defineConfig({
  testDir: 'tests/e2e', fullyParallel: true, retries: process.env.CI ? 1 : 0, workers: process.env.CI ? 4 : 6, reporter: [['list'], ['json', { outputFile: 'test-results/report.json' }]], timeout: 45_000,
  use: { baseURL: 'http://localhost:4322/sahil-labs/', trace: 'retain-on-failure' },
  webServer: { command: 'PORT=4322 node scripts/serve.mjs', url: 'http://localhost:4322/sahil-labs/', reuseExistingServer: false },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'], ...(exe ? { launchOptions: { executablePath: exe } } : {}) } },
    ...(all ? [{ name: 'firefox', use: { ...devices['Desktop Firefox'] }, testIgnore: /a11y|layout/ }, { name: 'webkit', use: { ...devices['Desktop Safari'] }, testIgnore: /a11y|layout/ }, { name: 'iphone', use: { ...devices['iPhone 14'] }, testMatch: /mobile/ }] : [])],
});
