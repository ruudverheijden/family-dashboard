import { api } from './api.js';
import { $, esc } from './helpers.js';
import { errorInForm } from './dialogs.js';

export function backupSettings() {
  return `<section class="settings-section">
      <h3>Dagelijkse back-ups</h3>
      <p id="backup-status" role="status">Back-ups laden…</p>
      <p>Dagkopieën worden 14 dagen bewaard. Ze bevatten privégegevens en zijn onversleuteld.</p>
      <button type="button" class="secondary" id="backup-resume" hidden>Koppelingen hervatten</button>
      <details><summary>Beschikbare dag- en herstelkopieën</summary><div id="backup-files" class="admin-links"></div></details>
    </section>
    <section class="settings-section">
      <h3>Een kopie downloaden</h3>
      <label for="backup-kind">Inhoud</label><select id="backup-kind"><option value="test">Testkopie zonder integraties en geheimen</option><option value="full">Volledige back-up inclusief geheimen</option></select>
      <label class="check-label" id="backup-agenda-option"><input type="checkbox" id="backup-agenda">Opgeslagen agenda-afspraken meenemen</label>
      <p>Een testkopie bevat echte namen en teksten. Profiel- en gezinsfoto’s gaan alleen in de volledige export mee.</p>
      <button type="button" class="secondary" id="backup-export">Export downloaden</button>
    </section>
    <section class="settings-section">
      <details id="backup-restore">
        <summary>Een back-up herstellen</summary>
        <p>Herstel vervangt alle huidige gegevens en instellingen. Vooraf wordt een herstelkopie gemaakt. Koppelingen blijven na herstel gepauzeerd tot je ze hervat.</p>
        <label for="backup-file">Kies een back-upbestand</label><input id="backup-file" type="file" accept=".db,.sqlite,.sqlite3">
        <p id="backup-preview" role="status"></p>
        <button type="button" class="danger" id="backup-import" hidden>Huidige database vervangen</button>
      </details>
    </section>`;
}

async function transfer(url, options = {}) {
  const response = await fetch(url, { ...options, headers: { 'X-Family-Request': '1' } });
  if (!response.ok) {
    const result = await response.json();
    throw new Error(result.detail || 'Back-upbewerking mislukt.');
  }
  return response;
}

export function bindBackups() {
  const status = $('#backup-status');
  const files = $('#backup-files');
  const resume = $('#backup-resume');
  const feedback = $('#admin-feedback');
  const restore = $('#backup-restore');
  const fileInput = $('#backup-file');
  const preview = $('#backup-preview');
  const replace = $('#backup-import');
  const kind = $('#backup-kind');
  const agenda = $('#backup-agenda');
  let selected = null;
  let checking = 0;

  async function inspect(name, load) {
    const sequence = ++checking;
    selected = null;
    replace.hidden = true;
    restore.open = true;
    preview.textContent = 'Back-up controleren…';
    try {
      const file = await load();
      if (sequence !== checking || !restore.isConnected) return;
      if (!file) {
        preview.textContent = '';
        return;
      }
      if (file.size > 100 * 1024 * 1024) throw new Error('Bestand is groter dan 100 MB.');
      const result = await (
        await transfer('/api/admin/backups/inspect', { method: 'POST', body: file })
      ).json();
      if (sequence !== checking || !restore.isConnected) return;
      selected = { file, name };
      const integrations = result.integrations
        ? 'Bevat integratie-instellingen en mogelijk geheimen.'
        : 'Bevat geen actieve koppelingen.';
      preview.textContent = `${name} · ${result.members} gezinsleden · ${result.tasks} taken · schema ${result.schema}. ${integrations}`;
      replace.hidden = false;
    } catch (error) {
      if (sequence === checking) preview.textContent = error.message;
    }
  }

  async function refresh() {
    const result = await api('/api/admin/backups');
    if (!status.isConnected) return;
    status.textContent =
      result.error ||
      (result.latest_daily
        ? `Laatste dagkopie ${result.latest_daily}`
        : 'Er is nog geen dagkopie.');
    resume.hidden = !result.integrations_paused;
    files.innerHTML =
      result.files
        .map(
          (name) =>
            `<div class="admin-backup-file"><a href="/api/admin/backups/download?name=${encodeURIComponent(name)}">${esc(name)}</a><button type="button" class="secondary small" data-restore-backup="${esc(name)}">Herstel voorbereiden</button></div>`
        )
        .join('') || '<p class="muted">Er zijn nog geen kopieën beschikbaar.</p>';
  }

  files.onclick = (event) => {
    const button = event.target.closest('[data-restore-backup]');
    if (!button || replace.disabled) return;
    const name = button.dataset.restoreBackup;
    fileInput.value = '';
    inspect(name, async () => {
      const response = await transfer(
        `/api/admin/backups/download?name=${encodeURIComponent(name)}`
      );
      return response.blob();
    });
    restore.querySelector('summary').focus();
  };
  kind.onchange = () => {
    $('#backup-agenda-option').hidden = kind.value !== 'test';
  };
  $('#backup-export').onclick = () => {
    window.location.href = `/api/admin/backups/export?kind=${kind.value}&agenda=${kind.value === 'test' && agenda.checked}`;
  };
  fileInput.onchange = () => {
    const file = fileInput.files[0];
    inspect(file?.name, () => file);
  };
  replace.onclick = async () => {
    if (
      !selected ||
      !window.confirm(
        `Back-up ‘${selected.name}’ terugzetten en alle huidige gegevens en instellingen vervangen?`
      )
    )
      return;
    replace.disabled = true;
    fileInput.disabled = true;
    restore.setAttribute('data-dialog-saving', '');
    try {
      await transfer('/api/admin/backups/import', { method: 'POST', body: selected.file });
      window.location.reload();
    } catch (error) {
      errorInForm(error);
      replace.disabled = false;
      fileInput.disabled = false;
      restore.removeAttribute('data-dialog-saving');
    }
  };
  resume.onclick = async () => {
    resume.disabled = true;
    try {
      await api('/api/admin/backups/resume', { method: 'POST' });
      await refresh();
      feedback.textContent = 'Koppelingen hervat.';
    } catch (error) {
      if (resume.isConnected) errorInForm(error);
    } finally {
      resume.disabled = false;
    }
  };
  refresh().catch((error) => {
    status.textContent = error.message;
  });
}
