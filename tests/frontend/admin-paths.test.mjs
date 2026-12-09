import { test } from 'node:test';
import assert from 'node:assert/strict';
import { adminPage, adminPath } from '../../app/static/js/admin-paths.js';

test('admin links round-trip to their category or detail page', () => {
  for (const page of [
    'family',
    'rewards',
    'savings',
    'dashboard',
    'integrations',
    'calendar',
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
  assert.equal(adminPath('home'), '/beheer/koppelingen/home-assistant');
});

test('unknown administration paths fall back locally without capturing other URLs', () => {
  assert.equal(adminPage('/beheer/onbekend'), 'family');
  assert.equal(adminPage('/beheer/punten-en-beloningen/spelprijzen/%2e%2e'), 'family');
  assert.equal(adminPage('/beheerders'), null);
  assert.equal(adminPage('/api/admin/settings'), null);
  assert.equal(adminPath('game-//example.test'), '/beheer');
});
