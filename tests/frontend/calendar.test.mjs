import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { calendarShell } = await import('../../app/static/js/calendar.js');
const { state } = await import('../../app/static/js/state.js');

test('calendar controls omit the next appointment and the calendar displays the event', () => {
  const day = '2026-12-14';
  Object.assign(state, {
    day,
    view: 'day',
    sub: 'agenda',
    data: {
      config: { timezone: 'Europe/Amsterdam' },
      members: [],
      tasks: [],
      routines: [],
      runs: [],
      groceries: [],
      events: []
    }
  });
  const event = { title: 'Gezinsafspraak', start: day, end: '2026-12-15', all_day: true };
  for (const events of [[], [event]]) {
    state.data.events = events;
    const markup = calendarShell();
    assert.doesNotMatch(markup, /next-agenda-item|Geen volgende afspraak gepland/);
    const [toolbar, calendar] = markup.split('<div class="calendar-layout">');
    assert.match(toolbar, />Vandaag</);
    assert.match(toolbar, /aria-label="Agendaweergave"/);
    assert.doesNotMatch(toolbar, /Gezinsafspraak/);
    if (events.length) assert.match(calendar, /<strong>Gezinsafspraak<\/strong>/);
  }
});

test('a profile selected for rewards does not filter the family planner', () => {
  const day = '2026-12-14';
  const members = [
    { id: 'alex', name: 'Alex' },
    { id: 'sam', name: 'Sam' }
  ];
  const tasks = members.map(({ id, name }) => ({
    id,
    title: `Taak voor ${name}`,
    members: [id],
    date: day,
    repeat: 'once'
  }));
  const routines = members.map(({ id, name }) => ({
    id: `routine-${id}`,
    title: `Routine voor ${name}`,
    members: [id],
    date: day,
    weekdays: [0],
    steps: [{ text: 'Tanden poetsen' }]
  }));
  const runs = [
    ...tasks.map((body) => ({ kind: 'tasks', body })),
    ...routines.map((body) => ({ kind: 'routines', body }))
  ].map(({ kind, body }) => ({
    id: `run-${body.id}`,
    template_id: body.id,
    kind,
    body,
    day,
    member: body.members[0],
    done: []
  }));
  Object.assign(state, {
    day,
    view: 'day',
    sub: 'rewards',
    member: 'alex',
    data: {
      config: { timezone: 'Europe/Amsterdam' },
      members,
      events: members.map(({ id, name }) => ({
        title: `Afspraak voor ${name}`,
        start: day,
        end: '2026-12-15',
        member: id,
        all_day: true
      })),
      tasks,
      routines,
      runs,
      groceries: [],
      balances: { alex: { available: 5, reserved: 0, balance: 5 } },
      rewards: [],
      reward_requests: [],
      point_transactions: []
    }
  });

  assert.match(calendarShell(), /data-member="alex" aria-pressed="true"/);
  assert.match(calendarShell(), /5 beschikbaar/);
  for (const [tab, titles] of [
    ['agenda', ['Afspraak', 'Taak', 'Routine']],
    ['tasks', ['Taak']],
    ['routines', ['Routine']]
  ]) {
    state.sub = tab;
    const markup = calendarShell();
    assert.doesNotMatch(markup, /Gezinsfilter|data-member=/);
    for (const title of titles) {
      for (const { name } of members) assert.ok(markup.includes(`${title} voor ${name}`));
    }
  }
});
