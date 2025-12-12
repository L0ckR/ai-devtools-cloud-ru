import { test, expect } from '@playwright/test';

const annotations = [
  { type: 'project', description: process.env.TESTOPS_PROJECT || 'cloud-calculator' },
  { type: 'test_plan', description: process.env.TESTOPS_PLAN || 'main-user-journey' },
];

const selectors = {
  welcome: 'calculator-welcome',
  welcomeHeader: 'calculator-welcome-header',
  welcomeConfigurator: 'calculator-welcome-configurator',
  welcomeSteps: 'calculator-welcome-steps',
  priceSummaryButton: 'calculator-price-summary-button',
  priceSummaryTitle: 'calculator-price-summary-title',
  priceSummaryProducts: 'calculator-price-summary-products',
  priceSummaryFooter: 'calculator-price-summary-footer-total',
  productTitle: 'calculator-product-title',
  productCounter: 'calculator-product-counter',
  stepperInput: 'field-stepper__input',
  stepperPlus: 'field-stepper__plus-button',
};

test.describe('Main user journey on cloud.ru/calculator', () => {
  test('reviews calculator layout and updates estimate summary', async ({ page }) => {
    test.info().annotations.push(...annotations);

    await test.step('Open calculator landing', async () => {
      await page.goto('/calculator');
      await expect(page.getByTestId(selectors.welcome)).toBeVisible();
      await expect(page.getByRole('heading', { name: /Калькулятор/i })).toBeVisible();
    });

    await test.step('Inspect configurator instructions', async () => {
      await expect(page.getByTestId(selectors.welcomeHeader)).toBeVisible();
      await expect(page.getByTestId(selectors.welcomeConfigurator)).toBeVisible();
      await expect(page.getByTestId(selectors.welcomeSteps)).toContainText(/Добавить сервис/i);
    });

    await test.step('Adjust default service quantity', async () => {
      const stepper = page.getByTestId(selectors.stepperInput).first();
      const plus = page.getByTestId(selectors.stepperPlus).first();
      const initialValue = await stepper.inputValue();
      await plus.click();
      await expect(stepper).not.toHaveValue(initialValue);
    });

    await test.step('Open price summary widget', async () => {
      await page.getByTestId(selectors.priceSummaryButton).click();
      await expect(page.getByTestId(selectors.priceSummaryTitle)).toBeVisible();
      await expect(page.getByTestId(selectors.priceSummaryProducts)).toBeVisible();
      await expect(page.getByTestId(selectors.priceSummaryFooter)).toBeVisible();
    });

    await test.step('Validate product card details', async () => {
      await expect(page.getByTestId(selectors.productTitle)).toBeVisible();
      await expect(page.getByTestId(selectors.productCounter)).toBeVisible();
    });
  });
});
