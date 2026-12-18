import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { bindBackups } = await import('../../app/static/js/backups.js');

test('test exports opt in to profile photos and restore requires confirmation', async ({
  mock
}) => {
  const elements = new Map();
  let download;
  globalThis.document = {
    body: { append() {} },
    createElement(tag) {
      assert.equal(tag, 'a');
      return {
        click() {
          assert.equal(this.download, '');
          download = this.href;
        },
        remove() {}
      };
    },
    querySelector(selector) {
      if (!elements.has(selector)) {
        elements.set(selector, {
          checked: false,
          isConnected: true,
          focus() {},
          setAttribute() {},
          removeAttribute() {}
        });
      }
      return elements.get(selector);
    }
  };
  const get = (name) => document.querySelector(`#backup-${name}`);
  const file = new File(['test backup'], 'samen-test.db');
  const uploads = [];
  let reloads = 0;
  globalThis.window = { location: { reload: () => reloads++ } };
  mock.method(globalThis, 'fetch', async (url, options) => {
    if (url.endsWith('/inspect')) return Response.json({ members: 1, tasks: 0, schema: 3 });
    if (url.endsWith('/import')) {
      uploads.push(options.body);
      return uploads.length === 1
        ? Response.json({ detail: 'Not Found' }, { status: 404 })
        : Response.json({ ok: true });
    }
    return Response.json({ files: [] });
  });

  bindBackups();
  get('kind').value = 'test';
  get('export').onclick();
  const exportParams = () => new URL(download, 'http://localhost').searchParams;
  assert.equal(exportParams().get('profile_photos'), 'false');
  get('profile-photos').checked = true;
  get('export').onclick();
  assert.equal(exportParams().get('profile_photos'), 'true');
  get('kind').value = 'full';
  get('kind').onchange();
  assert.equal(get('profile-photos-option').hidden, true);

  get('file').files = [file];
  get('file').onchange();
  await new Promise(setImmediate);
  assert.match(get('preview').textContent, /samen-test\.db · 1 gezinsleden/);

  get('import').onclick();
  assert.equal(get('confirmation').hidden, false);
  get('cancel').onclick();
  assert.equal(get('confirmation').hidden, true);
  assert.deepEqual(uploads, []);

  get('import').onclick();
  const firstAttempt = get('confirm').onclick();
  assert.equal(get('import-status').textContent, 'Back-up terugzetten…');
  await firstAttempt;
  assert.match(get('import-status').textContent, /serverversie via \/api\/health/);
  assert.equal(get('import').hidden, false);
  assert.equal(reloads, 0);

  get('import').onclick();
  await get('confirm').onclick();
  assert.deepEqual(uploads, [file, file]);
  assert.equal(reloads, 1);
});
