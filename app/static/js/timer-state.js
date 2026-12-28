import { remainingSeconds } from './countdown.js';

export const timerTypes = ['goal', 'regular'];
export const timerMinutes = [2, 3, 5, 10, 15];
export const maxTimerMinutes = 180;
export const maxTimerPoints = 10;

export function createTimer(type, minutes, memberIds, now, points, id) {
  const duration = minutes * 60000;
  return {
    id,
    type,
    memberIds: [...new Set(memberIds)],
    completedIds: [],
    points: type === 'goal' && memberIds.length ? points : 0,
    awardSuccess: true,
    decisions: {},
    submission: null,
    reviewed: false,
    adjustments: [],
    duration,
    end: now + duration,
    paused: null,
    // At one minute the start cue replaces the first warning.
    stage: type === 'goal' && duration <= 60000 ? 1 : 0,
    result: null
  };
}

export function remainingTime(timer, now) {
  return timer.result ? 0 : Math.max(0, timer.paused ?? timer.end - now);
}

export function timerSeconds(timer, now) {
  return remainingSeconds(remainingTime(timer, now), 0);
}

function warningStage(timer, left) {
  if (!left) return 3;
  if (timer.type === 'regular') return 0;
  return left <= 10000 ? 2 : left <= 60000 ? 1 : 0;
}

export function advanceTimer(timer, now) {
  if (timer.result || timer.paused !== null) return { timer, signal: null };
  const stage = warningStage(timer, remainingTime(timer, now));
  if (stage <= timer.stage) return { timer, signal: null };
  return {
    timer: {
      ...timer,
      stage,
      result: stage === 3 ? 'expired' : null,
      decisions:
        stage === 3
          ? Object.fromEntries(timer.completedIds.map((id) => [id, 'yes']))
          : timer.decisions
    },
    signal: stage === 3 ? 2 : 1
  };
}

export function toggleTimerPause(timer, now) {
  if (timer.result || !remainingTime(timer, now)) return timer;
  return timer.paused === null
    ? { ...timer, paused: remainingTime(timer, now) }
    : { ...timer, end: now + timer.paused, paused: null };
}

export function extendTimer(timer, now) {
  if (timer.result || timer.duration >= maxTimerMinutes * 60000 || !remainingTime(timer, now))
    return timer;
  const left = remainingTime(timer, now) + 60000;
  return {
    ...timer,
    duration: timer.duration + 60000,
    end: timer.end + 60000,
    paused: timer.paused === null ? null : left,
    stage: Math.min(timer.stage, warningStage(timer, left))
  };
}

export function completeTimerMember(timer, memberId, now) {
  if (timer.type !== 'goal' || timer.result || !remainingTime(timer, now)) return timer;
  if (!timer.memberIds.length && memberId === '')
    return { ...timer, result: 'completed', reviewed: true };
  if (!timer.memberIds.includes(memberId)) return timer;
  const completedIds = timer.completedIds.includes(memberId)
    ? timer.completedIds.filter((id) => id !== memberId)
    : [...timer.completedIds, memberId];
  const complete = completedIds.length === timer.memberIds.length;
  return {
    ...timer,
    completedIds,
    reviewed: complete && (!timer.points || !timer.awardSuccess),
    result: complete ? 'completed' : null,
    decisions: complete ? Object.fromEntries(completedIds.map((id) => [id, 'yes'])) : {}
  };
}

export function needsTimerReview(timer) {
  return (
    timer?.type === 'goal' &&
    (timer.result === 'expired' ||
      (timer.result === 'completed' && timer.points > 0 && timer.awardSuccess)) &&
    !!timer.memberIds.length &&
    !timer.reviewed
  );
}

export function decideTimerMember(timer, memberId, decision) {
  if (
    !needsTimerReview(timer) ||
    timer.submission ||
    !timer.memberIds.includes(memberId) ||
    !['yes', 'no'].includes(decision)
  )
    return timer;
  return { ...timer, decisions: { ...timer.decisions, [memberId]: decision } };
}

export function reviewReady(timer) {
  return (
    needsTimerReview(timer) &&
    timer.memberIds.every((id) => ['yes', 'no'].includes(timer.decisions[id]))
  );
}

export function previewTimerAdjustments(timer, balances, eligibleIds) {
  if (!timer.points) return [];
  return timer.memberIds
    .filter(
      (id) =>
        eligibleIds.includes(id) &&
        (timer.decisions[id] === 'no' || (timer.awardSuccess && timer.decisions[id] === 'yes'))
    )
    .map((member_id) => ({
      member_id,
      outcome: timer.decisions[member_id],
      amount:
        timer.decisions[member_id] === 'yes'
          ? timer.points
          : -Math.min(timer.points, Math.max(0, balances[member_id]?.available ?? 0)) || 0
    }));
}

export function finishTimerReview(timer, adjustments = []) {
  if (!reviewReady(timer)) return timer;
  return {
    ...timer,
    reviewed: true,
    submission: null,
    adjustments,
    result: timer.memberIds.every((id) => timer.decisions[id] === 'yes') ? 'completed' : 'expired'
  };
}

const stringIds = (ids) =>
  Array.isArray(ids) &&
  ids.every((id) => typeof id === 'string' && id.length > 0) &&
  new Set(ids).size === ids.length;

const validAdjustments = (adjustments, timer) =>
  Array.isArray(adjustments) &&
  stringIds(adjustments.map((d) => d?.member_id)) &&
  adjustments.every(
    (d) =>
      timer.memberIds.includes(d.member_id) &&
      timer.decisions[d.member_id] === d.outcome &&
      Number.isInteger(d.amount) &&
      (d.outcome === 'yes'
        ? timer.awardSuccess && d.amount === timer.points
        : d.outcome === 'no' && d.amount <= 0 && d.amount >= -timer.points)
  );

function validClock(timer) {
  return (
    !!timer &&
    timerTypes.includes(timer.type) &&
    Number.isInteger(timer.duration) &&
    timer.duration >= 60000 &&
    timer.duration <= maxTimerMinutes * 60000 &&
    Number.isFinite(timer.end) &&
    (timer.paused === null ||
      (Number.isFinite(timer.paused) && timer.paused > 0 && timer.paused <= timer.duration)) &&
    [0, 1, 2, 3].includes(timer.stage) &&
    [null, 'expired', 'completed'].includes(timer.result)
  );
}

export function validTimer(timer) {
  return (
    validClock(timer) &&
    typeof timer.id === 'string' &&
    !!timer.id &&
    stringIds(timer.memberIds) &&
    stringIds(timer.completedIds) &&
    timer.completedIds.every((id) => timer.memberIds.includes(id)) &&
    Number.isInteger(timer.points) &&
    timer.points >= 0 &&
    timer.points <= maxTimerPoints &&
    ((timer.type === 'goal' && timer.memberIds.length) || timer.points === 0) &&
    typeof timer.reviewed === 'boolean' &&
    typeof timer.awardSuccess === 'boolean' &&
    !!timer.decisions &&
    typeof timer.decisions === 'object' &&
    !Array.isArray(timer.decisions) &&
    Object.entries(timer.decisions).every(
      ([id, decision]) => timer.memberIds.includes(id) && ['yes', 'no'].includes(decision)
    ) &&
    validAdjustments(timer.adjustments, timer) &&
    (timer.submission === null ||
      (reviewReady(timer) &&
        !!timer.submission &&
        timer.submission.timer_id === timer.id &&
        timer.submission.points === timer.points &&
        validAdjustments(timer.submission.adjustments, timer) &&
        timer.submission.adjustments.length > 0))
  );
}

export function restoreTimer(value, newId) {
  if (value?.type === 'play') {
    value = {
      ...value,
      type: 'regular',
      stage: [1, 2].includes(value.stage) ? 0 : value.stage
    };
  }
  if (validTimer(value)) return value;
  // Keep the original penalty-only rules for a timer already started before the update.
  if (value && Number.isInteger(value.penalty) && Array.isArray(value.deductions)) {
    const { penalty, deductions, ...rest } = value;
    const convert = (items) =>
      items.map((item) => ({
        member_id: item?.member_id,
        outcome: 'no',
        amount: -item?.amount || 0
      }));
    if (
      deductions.every((item) => item && Number.isInteger(item.amount)) &&
      (!rest.submission ||
        (Array.isArray(rest.submission.deductions) &&
          rest.submission.deductions.every((item) => item && Number.isInteger(item.amount))))
    ) {
      const migrated = {
        ...rest,
        points: penalty,
        awardSuccess: false,
        adjustments: convert(deductions),
        submission: rest.submission
          ? {
              timer_id: rest.submission.timer_id,
              points: rest.submission.points,
              adjustments: convert(rest.submission.deductions)
            }
          : null
      };
      if (validTimer(migrated)) return migrated;
    }
  }
  // Older releases stored a single optional member, without points.
  if (!validClock(value) || typeof value.memberId !== 'string' || value.id !== undefined)
    return null;
  const { memberId, ...clock } = value;
  return {
    ...createTimer(clock.type, clock.duration / 60000, memberId ? [memberId] : [], 0, 0, newId),
    ...clock
  };
}
