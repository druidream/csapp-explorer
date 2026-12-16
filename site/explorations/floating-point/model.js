const SIGN = 0x8000;
const EXP_LIMIT = 31;
const FRACTION_UNIT = 1024;
export const TICK_POWER = 24;

function pattern(bits) {
  if (!Number.isInteger(bits) || bits < 0 || bits > 0xFFFF) {
    throw new RangeError("The pattern must fit in 16 bits.");
  }
  return bits;
}

export function hex(bits) {
  return "0x" + pattern(bits).toString(16).toUpperCase().padStart(4, "0");
}

// Ticks are exact integer multiples of 2^-24, the least positive subnormal.
// Even the largest binary16 finite magnitude needs only 40 bits of ticks.
export function decode(bits) {
  pattern(bits);
  const sign = bits >= SIGN ? 1 : 0;
  const exponent = Math.floor(bits / FRACTION_UNIT) % 32;
  const fraction = bits % FRACTION_UNIT;
  let kind, ticks, power;
  if (exponent === EXP_LIMIT) {
    kind = fraction === 0 ? "Infinity" : "NaN";
    ticks = null;
    power = null;
  } else if (exponent === 0) {
    kind = fraction === 0 ? "Zero" : "Subnormal";
    ticks = sign ? -fraction : fraction;
    power = 1 - 15;
  } else {
    kind = "Normal";
    const magnitude = (FRACTION_UNIT + fraction) * 2 ** (exponent - 1);
    ticks = sign ? -magnitude : magnitude;
    power = exponent - 15;
  }
  return { bits, sign, exponent, fraction, kind, ticks, power };
}

export function toggle(bits, index) {
  pattern(bits);
  if (!Number.isInteger(index) || index < 0 || index >= 16) throw new RangeError("Invalid binary16 bit index.");
  return bits ^ (1 << index);
}

// Strictly greater/smaller mathematical value. +0 and −0 are equal,
// so skip the duplicate zero when starting at either encoding.
export function adjacent(bits, direction) {
  if (direction !== -1 && direction !== 1) throw new RangeError("Choose previous (−1) or next (+1).");
  const d = decode(bits);
  if (d.kind === "NaN") return null;
  if (d.kind === "Zero") return direction > 0 ? 0x0001 : 0x8001;
  if (bits === 0x7C00 && direction > 0 || bits === 0xFC00 && direction < 0) return null;
  return d.sign ? bits - direction : bits + direction;
}

export function gap(left, right) {
  const a = decode(left).ticks;
  const b = decode(right).ticks;
  return a === null || b === null ? null : b - a;
}

export function exactDecimal(ticks, scale = TICK_POWER) {
  if (!Number.isSafeInteger(ticks) || !Number.isInteger(scale) || scale < 0 || scale > 25) {
    throw new RangeError("Expected integer ticks with a binary denominator through 2^25.");
  }
  const sign = ticks < 0 || Object.is(ticks, -0) ? "−" : "";
  const unscaled = BigInt(Math.abs(ticks)) * 5n ** BigInt(scale);
  const digits = unscaled.toString().padStart(scale + 1, "0");
  if (scale === 0) return sign + digits;
  const tail = digits.slice(-scale).replace(/0+$/, "");
  return sign + digits.slice(0, -scale) + (tail ? "." + tail : "");
}

export function display(value) {
  if (value.kind === "NaN") return "NaN";
  if (value.kind === "Infinity") return value.sign ? "−∞" : "+∞";
  if (value.kind === "Zero") return value.sign ? "−0" : "+0";
  return exactDecimal(value.ticks);
}

export function midpointDecimal(left, right) {
  const a = decode(left).ticks;
  const b = decode(right).ticks;
  return a === null || b === null ? null : exactDecimal(a + b, TICK_POWER + 1);
}
