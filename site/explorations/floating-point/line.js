import { adjacent, decode, exactDecimal } from "./model.js";

// Every finite binary16 position is an exact integer multiple of 2^-24.
export const MIN_SPAN = 4;
export const MAX_SPAN = 2 ** 41;
export const COMPARE_SPAN = 2 ** 18;
const LIMIT = 65504 * 2 ** 24;
const positions = [];
for (let bits = 0; bits <= 0xffff; bits++) {
  const x = decode(bits);
  if (x.ticks !== null && !Object.is(x.ticks, -0)) positions.push(x);
}
positions.sort((a,b) => a.ticks - b.ticks);

export function viewport(center, span) {
  return {center:Math.max(-LIMIT,Math.min(LIMIT,center)), span};
}
export function resize(view, direction) {
  return viewport(view.center, Math.min(MAX_SPAN, Math.max(MIN_SPAN, view.span * 2 ** direction)));
}
export function pan(view, direction) {
  return viewport(view.center + direction * view.span / 2, view.span);
}
export function bounds(view) {
  return [view.center - view.span / 2, view.center + view.span / 2];
}
export function coordinate(ticks, view) {
  return (ticks - bounds(view)[0]) / view.span;
}
function insertion(ticks, after = false) {
  let lo = 0, hi = positions.length;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (positions[m].ticks < ticks || after && positions[m].ticks === ticks) lo = m + 1;
    else hi = m;
  }
  return lo;
}
export function visibleValues(view) {
  const [left,right] = bounds(view);
  return positions.slice(insertion(left),insertion(right,true));
}
export function nearestVisible(view, fraction) {
  const [left,right] = bounds(view);
  const first = insertion(left), last = insertion(right,true) - 1;
  if (first > last) return null;
  const wanted = left + view.span * fraction;
  const a = Math.max(first, Math.min(last, insertion(wanted)));
  const b = Math.max(first, a - 1);
  return wanted - positions[b].ticks <= positions[a].ticks - wanted
    ? positions[b] : positions[a];
}

export function axisTicks(view) {
  const [left] = bounds(view);
  const points = Array.from({length:5}, (_,i) => left + i * view.span / 4);
  const labels = points.map(tickLabel);
  // Extremely tight view around a large value: preserve distinguishable
  // coordinates by labelling offsets, with the exact common origin stated.
  const origin = new Set(labels).size !== labels.length || labels.some(label => label.length > 11) ? view.center : null;
  return {origin, ticks: points.map((ticks,i) => {
    const offset = ticks - (origin ?? 0);
    return {ticks, label:origin === null ? labels[i] : (offset > 0 ? "+" : "") + tickLabel(offset),
      exact:exactDecimal(ticks)};
  })};
}

// Viewports zoom independently. This fixed, logarithmic axis compares their
// absolute gaps (not coordinates) from the very smallest to the largest.
export const GAP_EXPONENTS = [-24, -16, -8, 0, 5];
export function gapPosition(ticks) {
  if (ticks === null) return null;
  if (!Number.isSafeInteger(ticks) || ticks < 1 || ticks > 2 ** 29) {
    throw new RangeError("Expected a finite binary16 adjacent gap.");
  }
  return Math.log2(ticks) / 29;
}

export function tickLabel(ticks) {
  const exact = exactDecimal(ticks);
  if (exact.length <= 14) return exact;
  const short = (ticks / 2 ** 24).toExponential(5);
  const [digits, exponent] = short.split("e");
  // Trim zeroes so powers are still compact. Mark rounding only if it happened.
  return (Number(short) === ticks / 2 ** 24 ? "" : "≈") +
    digits.replace(/0+$/, "").replace(/\.$/, "").replace("-", "−") +
    "e" + exponent.replace("-", "−");
}
