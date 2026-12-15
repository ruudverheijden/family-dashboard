import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { renderAdminVersion } = await import('../../app/static/js/admin.js');

function versionFooter(content) {
  const footer = { textContent: 'Samen', isConnected: true };
  const metadata = content === undefined ? null : { content };
  const elements = new Map([
    ['#admin-version', footer],
    ['meta[name="app-version"]', metadata]
  ]);
  globalThis.document = { querySelector: (selector) => elements.get(selector) };
  return footer;
}

test('the admin footer displays the version from the rendered HTML', async ({ mock }) => {
  const footer = versionFooter('0.5.0');
  const fetch = mock.method(globalThis, 'fetch');

  await renderAdminVersion();

  assert.equal(footer.textContent, 'Samen · versie 0.5.0');
  assert.equal(fetch.mock.callCount(), 0);
});

for (const metadata of ['<!--APP_VERSION-->', undefined]) {
  test(`the admin footer uses the server version with ${metadata ?? 'missing metadata'}`, async ({
    mock
  }) => {
    const footer = versionFooter(metadata);
    const fetch = mock.method(globalThis, 'fetch', async () => Response.json({ version: '0.5.0' }));

    await renderAdminVersion();

    assert.equal(footer.textContent, 'Samen · versie 0.5.0');
    assert.equal(fetch.mock.callCount(), 1);
    assert.equal(fetch.mock.calls[0].arguments[0], '/api/health');
  });
}

test('the admin footer stays readable when health is unavailable', async ({ mock }) => {
  const footer = versionFooter('<!--APP_VERSION-->');
  mock.method(globalThis, 'fetch', async () => {
    throw new Error('Offline');
  });

  await renderAdminVersion();

  assert.equal(footer.textContent, 'Samen');
});
