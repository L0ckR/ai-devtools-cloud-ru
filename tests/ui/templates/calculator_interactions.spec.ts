import { test, expect } from '@playwright/test';

const summarySelectors = {
  root: 'calculator-price-summary',
  products: 'calculator-price-summary-products',
  footer: 'calculator-price-summary-footer',
  total: 'calculator-price-summary-footer-total',
  copyLink: 'calculator-price-summary-footer-copy-link',
  download: 'calculator-price-summary-footer-download',
};

test.describe('Interactive calculator widgets', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/calculator');
    await expect(page.getByTestId('calculator-welcome')).toBeVisible();
  });

  test('updates counters and reads the price summary', async ({ page }) => {
    const stepper = page.getByTestId('field-stepper__input').first();
    const plus = page.getByTestId('field-stepper__plus-button').first();

    await test.step('Increment resource amount', async () => {
      const before = await stepper.inputValue();
      await plus.click();
      await expect(stepper).not.toHaveValue(before);
    });

    await test.step('Expand and validate summary widget', async () => {
      await page.getByTestId('calculator-price-summary-button').click();
      await expect(page.getByTestId(summarySelectors.root)).toBeVisible();
      await expect(page.getByTestId(summarySelectors.products)).toBeVisible();
      await expect(page.getByTestId(summarySelectors.total)).toBeVisible();
    });

    await test.step('Trigger share/download controls', async () => {
      await expect(page.getByTestId(summarySelectors.copyLink)).toBeVisible();
      await expect(page.getByTestId(summarySelectors.download)).toBeVisible();
      await page.getByTestId(summarySelectors.copyLink).click();
      await page.getByTestId(summarySelectors.download).click();
    });
  });

  test('shows onboarding hints for new visitors', async ({ page }) => {
    await expect(page.getByTestId('calculator-welcome-summary')).toBeVisible();
    await expect(page.getByTestId('calculator-welcome-step')).toContainText(/Добавить сервис/i);
    await expect(page.getByTestId('calculator-welcome-step')).toContainText(/Настройте/i);
  });
});
