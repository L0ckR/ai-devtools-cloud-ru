import { defineConfig, devices } from '@playwright/test';
import fs from 'fs';

const baseURL = process.env.PLAYWRIGHT_BASE_URL || 'https://cloud.ru';
const storageState = process.env.PLAYWRIGHT_STORAGE || './.auth/state.json';

function ensureStorageStateHint(path: string) {
  if (!fs.existsSync(path)) {
    console.warn(`Storage state file not found at ${path}. Add a logged-in state or disable storageState.`);
  }
}

ensureStorageStateHint(storageState);

export default defineConfig({
  testDir: './tests/ui',
  timeout: 60_000,
  expect: {
    timeout: 10_000,
  },
  reporter: 'html',
  use: {
    baseURL,
    storageState,
    testIdAttribute: 'data-test-id',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
    {
      name: 'mobile-chrome',
      use: { ...devices['Pixel 5'], baseURL },
    },
  ],
});
