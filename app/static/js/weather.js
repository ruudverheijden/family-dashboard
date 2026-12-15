import { api } from './api.js';
import { $, esc } from './helpers.js';
import { state } from './state.js';

function condition(code, daylight = 1) {
  if (code === 0) return daylight === 0 ? ['🌙', 'Helder'] : ['☀️', 'Zonnig'];
  if (code === 1 || code === 2) return [daylight === 0 ? '☁️' : '⛅', 'Licht bewolkt'];
  if (code === 3) return ['☁️', 'Bewolkt'];
  if ([45, 48].includes(code)) return ['🌫️', 'Mist'];
  if ([51, 53, 55, 56, 57].includes(code)) return ['🌦️', 'Motregen'];
  if ([61, 63, 65, 66, 67, 80, 81, 82].includes(code)) return ['🌧️', 'Regen'];
  if ([71, 73, 75, 77, 85, 86].includes(code)) return ['🌨️', 'Sneeuw'];
  if ([95, 96, 99].includes(code)) return ['⛈️', 'Onweer'];
  return ['—', 'Onbekend'];
}

const temperature = (value) => (Number.isFinite(value) ? `${Math.round(value)}°` : '—');
const probability = (value) => (Number.isFinite(value) ? `${Math.round(value)}%` : '—');

function wind({ wind_speed_10m: speed, wind_direction_10m: degrees }) {
  if (!Number.isFinite(speed)) return 'Wind onbekend';
  const direction = Number.isFinite(degrees)
    ? ['N', 'NO', 'O', 'ZO', 'Z', 'ZW', 'W', 'NW'][Math.round(degrees / 45) % 8] || ''
    : '';
  const limit = [1, 6, 12, 20, 29, 39, 50, 62, 75, 89, 103, 118].findIndex((max) => speed < max);
  return `Wind ${direction} ${limit === -1 ? 12 : limit} Bft`;
}

let weather;
let pending;

function renderDetails() {
  const title = $('#weather-title');
  const body = $('#weather-details');
  const source = $('#weather-source');
  source.hidden = !weather?.forecast;
  title.textContent = weather?.place ? `Weer in ${weather.place}` : 'Weer';
  if (!weather?.forecast) {
    body.textContent = 'De weersverwachting is tijdelijk niet beschikbaar.';
    $('#weather-updated').textContent = '';
    return;
  }
  const { current, hourly, daily, updated_at: updated } = weather.forecast;
  const [symbol, description] = condition(current.weather_code, current.is_day);
  const localTime = new Intl.DateTimeFormat('nl-NL', {
    timeZone: weather.timezone,
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23'
  });
  const localDay = new Intl.DateTimeFormat('nl-NL', {
    timeZone: weather.timezone,
    weekday: 'long'
  });
  const dateKey = new Intl.DateTimeFormat('en-CA', {
    timeZone: weather.timezone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  });
  const today = dateKey.format(new Date());
  const isToday = (item) => item && dateKey.format(item.time * 1000) === today;
  const todayForecast = daily.find(isToday);
  const columns = (item) => {
    const [image, label] = condition(item.weather_code, item.is_day);
    return `<span role="img" aria-label="${label}">${image}</span>`;
  };
  const range = (item) =>
    `${temperature(item?.temperature_2m_min)} / ${temperature(item?.temperature_2m_max)}`;
  body.innerHTML = `
    <section class="weather-overview">
    <p class="weather-current"><span aria-hidden="true">${symbol}</span> <strong>${temperature(current.temperature_2m)}</strong> ${description}</p>
    <p class="small muted">Voelt als ${temperature(current.apparent_temperature)} · ${wind(current)} · Vandaag ${range(todayForecast)}</p>
    ${weather.stale ? '<p class="notice" role="status">Verversen lukt even niet. Je ziet de laatst opgehaalde verwachting.</p>' : ''}
    </section>
    <section aria-labelledby="weather-hours-title">
    <h3 id="weather-hours-title">Komende 12 uur</h3>
    <p class="small muted">De neerslagkans geldt voor het uur tot het getoonde tijdstip.</p>
    <ul class="weather-hours" tabindex="0" aria-label="Uurverwachting">${hourly
      .map(
        (item) =>
          `<li><strong>${localTime.format(item.time * 1000)}</strong>${columns(item)}<span>${temperature(item.temperature_2m)}</span><span aria-label="Neerslagkans ${probability(item.precipitation_probability)}">💧 ${probability(item.precipitation_probability)}</span></li>`
      )
      .join('')}</ul>
    </section>
    <section aria-labelledby="weather-days-title">
    <h3 id="weather-days-title">Komende 5 dagen</h3>
    <ul class="weather-days">${daily
      .map(
        (item) =>
          `<li><strong>${isToday(item) ? 'Vandaag' : localDay.format(item.time * 1000)}</strong>${columns(item)}<span>${range(item)}</span><span aria-label="Neerslagkans ${probability(item.precipitation_probability_max)}">💧 ${probability(item.precipitation_probability_max)}</span></li>`
      )
      .join('')}</ul></section>`;
  $('#weather-updated').textContent = ` · bijgewerkt ${new Intl.DateTimeFormat('nl-NL', {
    timeZone: weather.timezone,
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(updated))}`;
}

export async function refreshWeather(afterSettingsSave = false) {
  if (pending) {
    if (!afterSettingsSave) return pending;
    await pending;
    return refreshWeather();
  }
  pending = api('/api/weather', { cache: 'no-store' })
    .then((result) => {
      const changed = JSON.stringify(result) !== JSON.stringify(weather);
      weather = result;
      if (!changed) return;
      const button = $('#weather-toggle');
      button.hidden = !weather.enabled;
      const current = weather.forecast?.current;
      const [symbol, description] = current
        ? condition(current.weather_code, current.is_day)
        : ['🌡️', 'Weer niet beschikbaar'];
      const degrees = temperature(current?.temperature_2m);
      $('#weather-symbol').textContent = symbol;
      $('#weather-temperature').textContent = degrees;
      button.setAttribute('aria-label', `Weer: ${description}, ${degrees}`);
      if ($('#weather-dialog').open) renderDetails();
    })
    .catch(() => {
      if (weather?.forecast && !weather.stale) {
        weather = { ...weather, stale: true };
        if ($('#weather-dialog').open) renderDetails();
      }
    })
    .finally(() => {
      pending = null;
    });
  return pending;
}

export function bindWeather() {
  const dialog = $('#weather-dialog');
  $('#weather-toggle').onclick = () => {
    renderDetails();
    dialog.showModal();
  };
  $('#weather-close').onclick = () => dialog.close();
  refreshWeather();
  setInterval(() => {
    if (!document.hidden) refreshWeather();
  }, 60000);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) refreshWeather();
  });
}

export function weatherSettings(cfg) {
  return `<section class="settings-section"><h3>Weer</h3>
    <label class="check-label"><input type="checkbox" name="weather_enabled" ${cfg.weather_enabled ? 'checked' : ''}> Weer naast de klok tonen</label>
    <p id="weather-selected">Gekozen plaats: ${esc(cfg.weather_location?.name || 'geen')}</p>
    <label>Plaatsnaam<input type="search" id="weather-query" maxlength="80" placeholder="Amsterdam"></label>
    <button type="button" class="secondary" id="weather-search">Plaats zoeken</button>
    <label id="weather-results-label" hidden>Zoekresultaten<select id="weather-results"></select></label>
    <p id="weather-search-status" role="status"></p>
    <details id="weather-manual"><summary>Locatie handmatig invoeren</summary>
      <p class="muted">Vul de decimale coördinaten in. Een punt of komma mag als decimaalteken.</p>
      <label>Naam van weerlocatie<input type="text" id="weather-manual-name" maxlength="160"></label>
      <label>Breedtegraad<input type="text" id="weather-latitude" inputmode="decimal" placeholder="52,37"></label>
      <label>Lengtegraad<input type="text" id="weather-longitude" inputmode="decimal" placeholder="4,89"></label>
      <button type="button" class="secondary" id="weather-apply-location">Locatie gebruiken</button>
      <p id="weather-manual-status" role="status"></p>
    </details></section>`;
}

export function bindWeatherSettings(initial) {
  let selected = initial;
  const button = $('#weather-search');
  const query = $('#weather-query');
  const resultsLabel = $('#weather-results-label');
  const results = $('#weather-results');
  const status = $('#weather-search-status');
  const form = $('#edit-form');
  const manual = $('#weather-manual');
  const manualName = $('#weather-manual-name');
  const manualStatus = $('#weather-manual-status');
  const selectPlace = (place) => {
    selected = place;
    $('#weather-selected').textContent = `Gekozen plaats: ${place.name}`;
    state.dialogDirty = true;
  };
  const decimal = (input) => {
    const value = input.value.trim().replace(',', '.');
    return /^[-+]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(value) ? Number(value) : NaN;
  };
  $('#weather-apply-location').onclick = () => {
    const name = manualName.value.trim();
    const latitude = decimal($('#weather-latitude'));
    const longitude = decimal($('#weather-longitude'));
    if (!name || !(Math.abs(latitude) <= 90) || !(Math.abs(longitude) <= 180)) {
      manualStatus.textContent = 'Vul een plaatsnaam en geldige coördinaten in.';
      return;
    }
    selectPlace({ name, latitude, longitude });
    results.value = '';
    manualStatus.textContent = 'Locatie gekozen. Sla de instellingen op om deze te bewaren.';
  };
  let places = [];
  results.onchange = () => {
    if (!results.value) return;
    selectPlace(places[Number(results.value)]);
  };
  query.onkeydown = (event) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      button.click();
    }
  };
  button.onclick = async () => {
    button.disabled = true;
    resultsLabel.hidden = true;
    status.textContent = 'Plaatsen zoeken…';
    try {
      places = await api(
        '/api/admin/weather/locations?query=' + encodeURIComponent(query.value.trim())
      );
      if (!form.isConnected) return;
      results.replaceChildren(new Option('Kies een plaats', ''));
      places.forEach((place, index) => results.add(new Option(place.name, index)));
      resultsLabel.hidden = !places.length;
      status.textContent = places.length
        ? places.some((place) => place.source === 'local')
          ? 'De zoekdienst is niet bereikbaar. Dit zijn locaties uit de lokale stedenlijst.'
          : ''
        : 'Geen plaatsen gevonden. Je kunt de locatie ook handmatig invoeren.';
      if (!places.length) {
        manual.open = true;
        if (!manualName.value) manualName.value = query.value.trim();
      }
    } catch (error) {
      if (!form.isConnected) return;
      status.textContent = error.message;
      if (error.status !== 422) {
        manual.open = true;
        if (!manualName.value) manualName.value = query.value.trim();
      }
    } finally {
      button.disabled = false;
    }
  };
  return () => selected;
}
