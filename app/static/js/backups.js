import { api } from './api.js';
import { $, esc } from './helpers.js';
import { errorInForm } from './dialogs.js';

const backupApiMissing =
  'De server biedt deze back-upfunctie niet aan. Controleer de serverversie via /api/health. Start bij een oude lokale server het dashboard opnieuw vanuit de huidige projectmap.';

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
      <label class="check-label" id="backup-profile-photos-option"><input type="checkbox" id="backup-profile-photos">Profielfoto’s meenemen</label>
      <p>Een testkopie bevat echte namen en teksten. Profielfoto’s zijn optioneel. De gezinsfoto gaat mee in de volledige back-up. De Immich-fotocache staat los van beide exports.</p>
      <button type="button" class="secondary" id="backup-export">Export downloaden</button>
    </section>
    <section class="settings-section">
      <details id="backup-restore">
        <summary>Een back-up herstellen</summary>
        <p>Herstel vervangt alle huidige gegevens en instellingen. Vooraf wordt een herstelkopie gemaakt. Koppelingen blijven na herstel gepauzeerd tot je ze hervat.</p>
        <label for="backup-file">Kies een back-upbestand</label><input id="backup-file" type="file" accept=".db,.sqlite,.sqlite3">
        <p id="backup-preview" role="status"></p>
        <button type="button" class="danger" id="backup-import" hidden>Huidige database vervangen</button>
        <div id="backup-confirmation" role="group" aria-labelledby="backup-confirmation-message" hidden>
          <p id="backup-confirmation-message"></p>
          <div class="form-actions">
            <button type="button" class="secondary" id="backup-cancel">Annuleren</button>
            <button type="button" class="danger" id="backup-confirm">Back-up terugzetten</button>
          </div>
        </div>
        <p id="backup-import-status" role="status"></p>
      </details>
    </section>`;
}

async function transfer(url, options = {}) {
  const response = await fetch(url, { ...options, headers: { 'X-Family-Request': '1' } });
  if (!response.ok) {
    if (response.status === 404 && options.method === 'POST') throw new Error(backupApiMissing);
    const result = await response.json().catch(() => null);
    if (response.status === 413 && !result?.detail) {
      throw new Error(
        'De server heeft de upload geweigerd (HTTP 413). Controleer de uploadlimiet van je reverse proxy.'
      );
    }
    throw new Error(result?.detail || 'Back-upbewerking mislukt.');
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
  const confirmation = $('#backup-confirmation');
  const cancel = $('#backup-cancel');
  const importStatus = $('#backup-import-status');
  const kind = $('#backup-kind');
  const agenda = $('#backup-agenda');
  const profilePhotos = $('#backup-profile-photos');
  let selected = null;
  let checking = 0;

  async function inspect(name, load) {
    const sequence = ++checking;
    selected = null;
    replace.hidden = true;
    confirmation.hidden = true;
    importStatus.textContent = '';
    restore.open = true;
    preview.textContent = 'Back-up controleren…';
    try {
      const file = await load();
      if (sequence !== checking || !restore.isConnected) return;
      if (!file) {
        preview.textContent = '';
        return;
      }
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
            `<div class="admin-backup-file"><a download href="/api/admin/backups/download?name=${encodeURIComponent(name)}">${esc(name)}</a><button type="button" class="secondary small" data-restore-backup="${esc(name)}">Herstel voorbereiden</button></div>`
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
    $('#backup-profile-photos-option').hidden = kind.value !== 'test';
  };
  $('#backup-export').onclick = () => {
    const testCopy = kind.value === 'test';
    const query = new URLSearchParams({
      kind: kind.value,
      agenda: testCopy && agenda.checked,
      profile_photos: testCopy && profilePhotos.checked
    });
    const link = document.createElement('a');
    link.href = `/api/admin/backups/export?${query}`;
    link.download = '';
    document.body.append(link);
    link.click();
    link.remove();
  };
  fileInput.onchange = () => {
    const file = fileInput.files[0];
    inspect(file?.name, () => file);
  };
  replace.onclick = () => {
    if (!selected) return;
    $('#backup-confirmation-message').textContent =
      `Back-up ‘${selected.name}’ terugzetten en alle huidige gegevens en instellingen vervangen?`;
    replace.hidden = true;
    confirmation.hidden = false;
    importStatus.textContent = '';
    cancel.focus();
  };
  cancel.onclick = () => {
    confirmation.hidden = true;
    replace.hidden = false;
    replace.focus();
  };
  $('#backup-confirm').onclick = async () => {
    if (!selected || confirmation.hidden || replace.disabled) return;
    confirmation.hidden = true;
    replace.disabled = true;
    fileInput.disabled = true;
    restore.setAttribute('data-dialog-saving', '');
    importStatus.textContent = 'Back-up terugzetten…';
    try {
      await transfer('/api/admin/backups/import', { method: 'POST', body: selected.file });
      window.location.reload();
    } catch (error) {
      importStatus.textContent = error.message;
      replace.disabled = false;
      replace.hidden = false;
      fileInput.disabled = false;
      restore.removeAttribute('data-dialog-saving');
      replace.focus();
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
    status.textContent = error.status === 404 ? backupApiMissing : error.message;
  });
}
