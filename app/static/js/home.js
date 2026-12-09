import { state } from './state.js';
import { empty, esc } from './helpers.js';
import { icon } from './icons.js';

export function homeDashboardUrl({ ha_url, ha_dashboard }) {
  return ha_url ? `${ha_url.replace(/\/+$/, '')}${ha_dashboard}` : '';
}

export function homeView() {
  const url = homeDashboardUrl(state.data.config);
  return `<section class="integration">${url ? `<iframe id="ha-dashboard" class="ha-dashboard" src="${esc(url)}" title="Home Assistant-dashboard" allow="fullscreen; clipboard-read; clipboard-write" referrerpolicy="no-referrer"></iframe>` : empty('Verbind je huis.', 'Stel in Beheer het Home Assistant-serveradres en het dashboardpad in.', 'home', `<button class="primary" data-action="admin" data-integration="home">${icon('settings')}Home Assistant instellen</button>`)}</section>`;
}
