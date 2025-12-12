import { test, expect } from '@playwright/test';

const calculators = [
  {
    name: 'Evolution Compute',
    path: '/calculator/compute',
    payload: { cpu: '8', ram: '32', disk: '250' },
  },
  {
    name: 'Kubernetes',
    path: '/calculator/kubernetes',
    payload: { workers: '3', cpuPerNode: '4', ramPerNode: '8' },
  },
];

test.describe('Interactive calculator templates', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/calculator');
    await expect(page.getByRole('heading', { name: /price calculator/i })).toBeVisible();
  });

  for (const calc of calculators) {
    test(`${calc.name} calculator updates estimate`, async ({ page }) => {
      test.info().annotations.push({ type: 'calculator', description: calc.name });

      await test.step('Open calculator', async () => {
        await page.getByRole('link', { name: new RegExp(calc.name, 'i') }).click();
        await expect(page).toHaveURL(new RegExp(calc.path));
      });

      await test.step('Populate form controls', async () => {
        for (const [field, value] of Object.entries(calc.payload)) {
          await page.getByTestId(`input-${field}`).fill(value);
        }
      });

      await test.step('Recalculate and validate summary', async () => {
        await page.getByRole('button', { name: /recalculate|update|apply/i }).click();
        await expect(page.getByText(/estimated cost/i)).toBeVisible();
        await expect(page.getByTestId('estimate-summary')).toContainText('$');
      });

      await test.step('Add to shared estimate', async () => {
        await page.getByRole('button', { name: /add to estimate/i }).click();
        await expect(page.getByText(/added to estimate/i)).toBeVisible();
      });
    });
  }
});
