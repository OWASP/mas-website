import { test, expect } from '@playwright/test';

const guides = '/contributing/writing-content/';

test('writing guide links use the published paths', async ({ page }) => {
  await page.goto(guides);
  const article = page.locator('article');
  await expect(article.locator('a[href$="mastg-test/"]')).toBeVisible();
  await expect(article.locator('a[href$="mastg-demo-tooling/frida/"]')).toBeVisible();
});

test('old Markdown fragments still target the corresponding heading or style link', async ({ page }) => {
  await page.goto(`${guides}markdown.instructions/#comments`);
  await expect(page).toHaveURL(`${guides}markdown-writing/#comments`);
  await expect(page.locator('article #comments')).toHaveCount(1);
  await expect(page.locator('article h2#comments, article h2#mkdocs-admonitions:has(#comments)')).toBeVisible();
  await expect(page.locator('article #contractions')).toHaveCount(1);
  await expect(page.locator('article h3#contractions, article a#contractions[href$="#contractions"]')).toBeVisible();
});

test('old guide links preserve the section and let readers edit the source', async ({ page }) => {
  const section = 'use-and-validation-of-frida-apis';
  await page.goto(`${guides}mastg-frida-scripts.instructions/#${section}`);
  await expect(page).toHaveURL(`${guides}mastg-demo-tooling/frida/#${section}`);
  await expect(page.locator(`article #${section}`)).toBeVisible();
  const edit = page.locator('article a[href*="/edit/master/"]');
  const repo = 'https://github.com/OWASP/mastg/edit/master';
  expect([
    `${repo}/.github/instructions/mastg-frida-scripts.instructions.md`,
    `${repo}/.agents/skills/mastg-demo-tooling/references/frida.md`,
  ]).toContain(await edit.getAttribute('href'));
});
