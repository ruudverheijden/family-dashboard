import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceTimer,
  createTimer,
  completeTimerMember,
  decideTimerMember,
  finishTimerReview,
  needsTimerReview,
  previewTimerAdjustments,
  restoreTimer,
  reviewReady,
  extendTimer,
  remainingTime,
  timerSeconds,
  toggleTimerPause,
  validTimer
} from '../../app/static/js/timer-state.js';
import { formatCountdown } from '../../app/static/js/countdown.js';

test('absolute time, rounding and restore survive a delayed browser tick', () => {
  const timer = createTimer('goal', 2, [], 1000, 0, 'timer');
  assert.equal(formatCountdown(timerSeconds(timer, 1000)), '02:00');
  assert.equal(timerSeconds(timer, 1001), 120);
  assert.equal(timerSeconds(timer, 61000), 60);
  const restored = JSON.parse(JSON.stringify(timer));
  assert.ok(validTimer(restored));
  const result = advanceTimer(restored, 180000);
  assert.equal(result.timer.result, 'expired');
  assert.equal(result.signal, 2);
  assert.equal(advanceTimer(result.timer, 180001).signal, null);
});

test('only goal timers issue single warnings at one minute and ten seconds', () => {
  const timer = createTimer('goal', 2, [], 0, 0, 'timer');
  assert.equal(advanceTimer(timer, 59999).signal, null);
  const warning = advanceTimer(timer, 60000);
  assert.equal(warning.signal, 1);
  assert.equal(advanceTimer(warning.timer, 60001).signal, null);
  const finalWarning = advanceTimer(warning.timer, 110000);
  assert.equal(finalWarning.signal, 1);
  assert.equal(advanceTimer(finalWarning.timer, 119999).signal, null);
  assert.equal(advanceTimer(finalWarning.timer, 120000).signal, 2);
  const short = createTimer('goal', 1, [], 0, 0, 'timer');
  assert.equal(advanceTimer(short, 0).signal, null);
  assert.equal(advanceTimer(short, 50000).signal, 1);
  const ordinary = createTimer('regular', 2, [], 0, 0, 'timer');
  assert.equal(advanceTimer(ordinary, 119999).signal, null);
  assert.equal(advanceTimer(ordinary, 120000).signal, 2);
});

test('pause preserves exact remaining time and extension rearms warning', () => {
  const timer = createTimer('goal', 2, [], 0, 0, 'timer');
  const warning = advanceTimer(timer, 65000).timer;
  const paused = toggleTimerPause(warning, 65000);
  assert.equal(remainingTime(paused, 1000000), 55000);
  assert.equal(advanceTimer(paused, 1000000).signal, null);
  const extended = extendTimer(paused, 1000000);
  assert.equal(remainingTime(extended, 1000000), 115000);
  assert.equal(extended.duration, 180000);
  assert.equal(extended.stage, 0);
  const resumed = toggleTimerPause(extended, 1000000);
  assert.equal(resumed.end, 1115000);
  assert.equal(advanceTimer(resumed, 1055000).signal, 1);
  assert.equal(advanceTimer(resumed, 1115000).timer.result, 'expired');
});

test('stored timer is validated and extension is bounded', () => {
  const timer = createTimer('regular', 180, ['child'], 0, 0, 'timer');
  assert.ok(validTimer(timer));
  assert.equal(extendTimer(timer, 0), timer);
  assert.equal(validTimer({ ...timer, type: 'unknown' }), false);
  assert.equal(validTimer({ ...timer, paused: -1 }), false);
});

test('multiple children finish individually and all done requires confirmation before awarding points', () => {
  const timer = createTimer('goal', 2, ['alex', 'sam'], 0, 3, 'timer');
  const first = completeTimerMember(timer, 'alex', 1000);
  assert.deepEqual(first.completedIds, ['alex']);
  assert.equal(first.result, null);
  const undone = completeTimerMember(first, 'alex', 2000);
  assert.deepEqual(undone.completedIds, []);
  const finished = completeTimerMember(first, 'sam', 3000);
  assert.equal(finished.result, 'completed');
  assert.equal(finished.reviewed, false);
  assert.deepEqual(finished.adjustments, []);
  assert.equal(needsTimerReview(finished), true);
  assert.ok(reviewReady(finished));
  assert.deepEqual(previewTimerAdjustments(finished, {}, ['alex', 'sam']), [
    { member_id: 'alex', outcome: 'yes', amount: 3 },
    { member_id: 'sam', outcome: 'yes', amount: 3 }
  ]);
  const noPoints = completeTimerMember(
    createTimer('goal', 2, ['alex'], 0, 0, 'timer'),
    'alex',
    1000
  );
  assert.equal(needsTimerReview(noPoints), false);
  assert.equal(completeTimerMember(timer, 'alex', 120000), timer);
});

test('expiry preselects completed children; success earns points and failure deducts available points', () => {
  const timer = createTimer('goal', 2, ['alex', 'sam', 'kim'], 0, 3, 'timer');
  const first = completeTimerMember(timer, 'alex', 1000);
  const expired = advanceTimer(first, 120000).timer;
  assert.ok(needsTimerReview(expired));
  assert.deepEqual(expired.decisions, { alex: 'yes' });
  assert.equal(reviewReady(expired), false);
  const no = decideTimerMember(expired, 'sam', 'no');
  const ready = decideTimerMember(no, 'kim', 'no');
  assert.ok(reviewReady(ready));
  const adjustments = previewTimerAdjustments(
    ready,
    {
      alex: { available: 20 },
      sam: { available: 2 },
      kim: { available: -1 }
    },
    ['alex', 'sam', 'kim']
  );
  assert.deepEqual(adjustments, [
    { member_id: 'alex', outcome: 'yes', amount: 3 },
    { member_id: 'sam', outcome: 'no', amount: -2 },
    { member_id: 'kim', outcome: 'no', amount: 0 }
  ]);
  const pending = { ...ready, submission: { timer_id: 'timer', points: 3, adjustments } };
  assert.ok(validTimer(pending));
  assert.deepEqual(restoreTimer(JSON.parse(JSON.stringify(pending)), 'new'), pending);
  assert.equal(decideTimerMember(pending, 'sam', 'yes'), pending);
  const reviewed = finishTimerReview(pending, adjustments);
  assert.equal(needsTimerReview(reviewed), false);
  assert.equal(reviewed.result, 'expired');
  assert.deepEqual(reviewed.adjustments, adjustments);
  assert.ok(validTimer(reviewed));
});

test('points are disabled for general timers and previous single-member sessions migrate', () => {
  assert.equal(createTimer('regular', 2, ['alex'], 0, 5, 'timer').points, 0);
  assert.equal(createTimer('goal', 2, [], 0, 5, 'timer').points, 0);
  const legacy = {
    type: 'goal',
    memberId: 'alex',
    duration: 120000,
    end: 121000,
    paused: null,
    stage: 0,
    result: null
  };
  const migrated = restoreTimer(legacy, 'new');
  assert.ok(validTimer(migrated));
  assert.deepEqual(migrated.memberIds, ['alex']);
  assert.equal(migrated.points, 0);
  assert.equal(migrated.end, legacy.end);
  assert.equal(restoreTimer({ ...legacy, duration: -1 }, 'new'), null);
});

test('a saved play timer resumes as a regular timer with the same remaining time', () => {
  const timer = createTimer('regular', 2, ['alex'], 0, 0, 'timer');
  const paused = toggleTimerPause(timer, 65000);
  const restored = restoreTimer({ ...paused, type: 'play', stage: 1 }, 'new');
  assert.deepEqual(restored, paused);
  const resumed = toggleTimerPause(restored, 90000);
  assert.equal(advanceTimer(resumed, 135000).signal, null);
  assert.equal(advanceTimer(resumed, 145000).signal, 2);

  const legacy = {
    type: 'play',
    memberId: 'alex',
    duration: timer.duration,
    end: timer.end,
    paused: null,
    stage: 1,
    result: null
  };
  assert.deepEqual(restoreTimer(legacy, 'timer'), timer);
});

test('all children can be confirmed as successful after time runs out', () => {
  const timer = createTimer('goal', 2, ['alex', 'sam'], 0, 3, 'timer');
  const expired = advanceTimer(timer, 120000).timer;
  const decided = decideTimerMember(decideTimerMember(expired, 'alex', 'yes'), 'sam', 'yes');
  assert.ok(reviewReady(decided));
  const adjustments = previewTimerAdjustments(decided, {}, ['alex', 'sam']);
  assert.deepEqual(adjustments, [
    { member_id: 'alex', outcome: 'yes', amount: 3 },
    { member_id: 'sam', outcome: 'yes', amount: 3 }
  ]);
  const reviewed = finishTimerReview(decided, adjustments);
  assert.equal(reviewed.result, 'completed');
  assert.ok(validTimer(reviewed));
});

test('a pending penalty-only timer retains the original rules and migrates its receipt', () => {
  const { points, awardSuccess, adjustments, ...timer } = createTimer(
    'goal',
    2,
    ['alex', 'sam'],
    0,
    3,
    'timer'
  );
  const deductions = [{ member_id: 'sam', amount: 2 }];
  const old = {
    ...timer,
    penalty: points,
    deductions: [],
    result: 'expired',
    decisions: { alex: 'yes', sam: 'no' },
    submission: { timer_id: 'timer', points, deductions }
  };
  const migrated = restoreTimer(old, 'new');
  assert.ok(validTimer(migrated));
  assert.equal(migrated.awardSuccess, false);
  assert.deepEqual(migrated.submission.adjustments, [
    { member_id: 'sam', outcome: 'no', amount: -2 }
  ]);
  assert.deepEqual(
    previewTimerAdjustments(migrated, { sam: { available: 2 } }, ['alex', 'sam']),
    migrated.submission.adjustments
  );
});
