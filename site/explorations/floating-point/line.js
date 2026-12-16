import { adjacent, decode, exactDecimal } from "./model.js";

// Keep coordinates in exact multiples of 2^-24 until rendering.
export function localLine(bits) {
  const value = decode(bits);
  if (value.ticks === null) return [];
  const points = [[adjacent(bits, -1), "previous"], [bits, "current"], [adjacent(bits, 1), "next"]]
    .filter(([b]) => b !== null && decode(b).ticks !== null)
    .map(([b, role]) => ({role, ticks: decode(b).ticks || 0, kind: decode(b).kind}));
  const min = points[0].ticks;
  const span = points.at(-1).ticks - min;
  return points.map(point => ({...point, offset: point.ticks - min, span}));
}

// Local axes zoom independently. This fixed, logarithmic axis compares their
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
