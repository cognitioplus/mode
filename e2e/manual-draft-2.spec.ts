import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

// 1.38.0: Consolidated Draft 2.0 in the Library: text, figure, SOP link, screen width and keyboard access.
test('the Manual, Draft 2.0, reads well in the Library', async ({ page }) => {
  await page.goto('/library/doc/eafa0947-d859-57e8-b93e-affd8500f0a5'); // Chapter 4
  await expect(page.getByText('Consolidated Draft 2.0').first()).toBeVisible({ timeout: 20_000 });
  const over = await page.evaluate(() => document.querySelector('article')!.getBoundingClientRect().right - document.documentElement.clientWidth);
  expect(over).toBeLessThanOrEqual(0);
  const img = page.locator('article img').first();
  await img.scrollIntoViewIfNeeded();
  await expect.poll(() => img.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBeGreaterThan(0);
  await page.locator('article a', { hasText: /^SOP 4-/ }).first().click();
  await expect(page.locator('article h1').filter({ hasText: /^SOP 4-/ })).toBeVisible({ timeout: 15_000 });
  const r = await new AxeBuilder({ page }).include('article').withTags(['wcag2a', 'wcag2aa']).analyze();
  expect(r.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical').map((v) => v.id)).toEqual([]);
});
