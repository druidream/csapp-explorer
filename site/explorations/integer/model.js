export const WIDTHS = Object.freeze([4, 8, 16]);

export function limits(width) {
  if (!WIDTHS.includes(width)) throw new RangeError("Choose a 4-bit, 8-bit, or 16-bit width.");
  const modulus = 2 ** width;
  const signWeight = modulus / 2;
  return { modulus, signWeight, tMin: -signWeight, tMax: signWeight - 1, uMax: modulus - 1, zero: 0 };
}

function checkPattern(width, pattern) {
  const info = limits(width);
  if (!Number.isInteger(pattern) || pattern < 0 || pattern > info.uMax) {
    throw new RangeError("The bit pattern must fit the selected width.");
  }
  return info;
}

export function interpret(width, pattern) {
  const { modulus, signWeight } = checkPattern(width, pattern);
  const signSet = pattern >= signWeight;
  return {
    binary: pattern.toString(2).padStart(width, "0"),
    hexadecimal: "0x" + pattern.toString(16).toUpperCase().padStart(width / 4, "0"),
    unsigned: pattern,
    signed: signSet ? pattern - modulus : pattern,
    signSet,
  };
}

export function weights(width, index) {
  limits(width);
  if (!Number.isInteger(index) || index < 0 || index >= width) throw new RangeError("Invalid bit index.");
  const unsigned = 2 ** index;
  const isSign = index === width - 1;
  return { index, isSign, unsigned, signed: isSign ? -unsigned : unsigned };
}

export function toggle(width, pattern, index) {
  checkPattern(width, pattern);
  const { unsigned: weight } = weights(width, index);
  return Math.floor(pattern / weight) % 2 === 1 ? pattern - weight : pattern + weight;
}

export function preset(width, name) {
  const { signWeight, uMax, tMax } = limits(width);
  switch (name) {
    case "tmin": return signWeight;
    case "tmax": return tMax;
    case "umax": return uMax;
    case "zero": return 0;
    default: throw new RangeError("Unknown boundary value.");
  }
}

export function resize(oldWidth, newWidth, pattern) {
  checkPattern(oldWidth, pattern);
  return pattern % limits(newWidth).modulus;
}

export function step(width, pattern, delta) {
  if (delta !== 1 && delta !== -1) throw new RangeError("The step must be +1 or −1.");
  const { modulus, tMin, tMax } = checkPattern(width, pattern);
  const before = interpret(width, pattern);
  const raw = pattern + delta;
  const next = (raw + modulus) % modulus;
  return {
    next,
    before,
    after: interpret(width, next),
    unsignedWrap: raw < 0 || raw >= modulus,
    signedBoundary: before.signed + delta < tMin || before.signed + delta > tMax,
  };
}
