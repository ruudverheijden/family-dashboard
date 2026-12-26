import { test } from 'node:test';
import assert from 'node:assert/strict';
import { adminPage, adminPageAt, adminPath, adminUrl } from '../../app/static/js/admin-paths.js';

test('admin links round-trip to their category or detail page', () => {
  for (const page of [
    'family',
    'rewards',
    'savings',
    'dashboard',
    'integrations',
    'calendar',
    'contacts',
    'home',
    'immich',
    'device',
    'backups',
    'game-maze',
    'game-photo-memory'
  ]) {
    const path = adminPath(page);
    assert.equal(adminPage(path), page);
    assert.equal(adminPage(path + '/'), page);
  }
  assert.equal(adminPath('contacts'), '/beheer/koppelingen/contacten');
  assert.equal(adminPath('home'), '/beheer/koppelingen/home-assistant');
});

test('unknown administration paths fall back locally without capturing other URLs', () => {
  assert.equal(adminPage('/beheer/onbekend'), 'family');
  assert.equal(adminPage('/beheer/punten-en-beloningen/spelprijzen/%2e%2e'), 'family');
  assert.equal(adminPage('/beheerders'), null);
  assert.equal(adminPage('/api/admin/settings'), null);
  assert.equal(adminPath('game-//example.test'), '/beheer');
});

test('admin navigation uses the dashboard URL when server routes are unavailable', () => {
  const dashboard = new URL('http://dashboard.test/?screen=wall#calendar');
  const path = adminUrl('backups', dashboard, false);
  assert.equal(path, '/?screen=wall#/beheer/back-up-en-herstel');
  const reload = new URL(path, dashboard);
  assert.equal(reload.pathname + reload.search, '/?screen=wall');
  assert.equal(adminPageAt(reload), 'backups');
  assert.equal(adminUrl('home', reload, false), '/?screen=wall#/beheer/koppelingen/home-assistant');
  assert.equal(adminUrl('backups', dashboard, true), '/beheer/back-up-en-herstel');
  assert.equal(adminPageAt(dashboard), null);
});
