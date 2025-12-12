import { test, expect, Page } from '@playwright/test';

const USERS = {
  primary: {
    email: process.env.PLAYWRIGHT_USER_EMAIL || 'qa@example.com',
    password: process.env.PLAYWRIGHT_USER_PASSWORD || 'set-password',
  },
};

async function signIn(page: Page) {
  await test.step('Open login', async () => {
    await page.goto('/login');
    await expect(page).toHaveURL(/login/);
  });

  await test.step('Submit credentials', async () => {
    await page.getByLabel('Email').fill(USERS.primary.email);
    await page.getByLabel('Password').fill(USERS.primary.password);
    await page.getByRole('button', { name: /sign in/i }).click();
  });

  await test.step('Verify dashboard', async () => {
    await expect(page).toHaveURL(/dashboard/);
    await expect(page.getByRole('heading', { name: /price calculator/i })).toBeVisible();
  });
}

// Main navigation template that can be adjusted per release notes or new offerings.
test.describe('Main user journey: catalog → service → estimate → order', () => {
  test('creates a quote from catalog and reaches order confirmation', async ({ page, baseURL }) => {
    test.info().annotations.push(
      { type: 'project', description: process.env.TESTOPS_PROJECT || 'price-calculator' },
      { type: 'test_plan', description: process.env.TESTOPS_PLAN || 'main-user-journey' }
    );

    await signIn(page);

    await test.step('Open products catalog', async () => {
      await page.goto('/catalog');
      await expect(page).toHaveURL(/catalog/);
      await expect(page.getByRole('heading', { name: /cloud products/i })).toBeVisible();
    });

    await test.step('Open compute service card', async () => {
      await page.getByRole('link', { name: /evolution compute/i }).click();
      await expect(page).toHaveURL(/compute/);
    });

    await test.step('Configure service in calculator', async () => {
      await page.getByTestId('cpu-slider').fill('4');
      await page.getByTestId('ram-slider').fill('16');
      await page.getByTestId('disk-size').fill('100');
      await page.getByRole('button', { name: /add to estimate/i }).click();
      await expect(page.getByText(/estimate total/i)).toBeVisible();
    });

    await test.step('Review estimate and go to order', async () => {
      await page.getByRole('link', { name: /view estimate/i }).click();
      await expect(page).toHaveURL(/estimate/);
      await expect(page.getByText(/evolution compute/i)).toBeVisible();
      await page.getByRole('button', { name: /proceed to order/i }).click();
    });

    await test.step('Fill order details', async () => {
      await page.getByLabel('Project').fill(process.env.CLOUD_PROJECT || 'demo-project');
      await page.getByLabel('Contact phone').fill(process.env.CONTACT_PHONE || '+7 900 000-00-00');
      await page.getByRole('button', { name: /confirm order/i }).click();
    });

    await test.step('Verify confirmation screen', async () => {
      await expect(page.getByText(/order created/i)).toBeVisible();
      await expect(page.getByText(/estimate id/i)).toBeVisible();
    });
  });
});
