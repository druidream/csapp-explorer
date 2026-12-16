import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

// Load the exact browser module without adding package metadata to the hosted site.
const source = await readFile(new URL("../site/explorations/integer/model.js", import.meta.url));
const { WIDTHS, interpret, limits, preset, resize, step, toggle, weights } =
  await import("data:text/javascript;base64," + source.toString("base64"));

test("same 4-bit pattern has two correct readings", () => {
  assert.deepEqual(interpret(4, 9), {
    binary: "1001", hexadecimal: "0x9", unsigned: 9, signed: -7, signSet: true,
  });
  assert.equal(interpret(16, 1).binary, "0000000000000001");
  assert.equal(interpret(16, 1).hexadecimal, "0x0001");
  assert.equal(interpret(8, 10).hexadecimal, "0x0A");
});

test("boundary presets have correct bits and readings", () => {
  for (const [w, min, max, umax, minHex, maxHex, uHex, zeroHex] of [
    [4, -8, 7, 15, "0x8", "0x7", "0xF", "0x0"],
    [8, -128, 127, 255, "0x80", "0x7F", "0xFF", "0x00"],
    [16, -32768, 32767, 65535, "0x8000", "0x7FFF", "0xFFFF", "0x0000"],
  ]) {
    assert.deepEqual(
      ["tmin", "tmax", "umax", "zero"].map(k => interpret(w, preset(w, k)).hexadecimal),
      [minHex, maxHex, uHex, zeroHex],
    );
    assert.deepEqual(
      ["tmin", "tmax", "umax", "zero"].map(k => interpret(w, preset(w, k)).signed),
      [min, max, -1, 0],
    );
    assert.equal(interpret(w, preset(w, "umax")).unsigned, umax);
    assert.equal(limits(w).tMin, min);
  }
});

test("the sign bit carries a negative weight only in two’s complement", () => {
  for (const w of WIDTHS) {
    assert.deepEqual(weights(w, w - 1), {
      index: w - 1, isSign: true, unsigned: 2 ** (w - 1), signed: -(2 ** (w - 1)),
    });
    for (let bit = 0; bit < w - 1; bit++) {
      const f = weights(w, bit);
      assert.equal(f.unsigned, f.signed);
      assert.equal(f.isSign, false);
    }
  }
});

test("every supported bit pattern round-trips and matches its independent signed reading", () => {
  let count = 0;
  for (const w of WIDTHS) {
    const bound = 1 << w;
    for (let pattern = 0; pattern < bound; pattern++) {
      const v = interpret(w, pattern);
      assert.equal(v.unsigned, pattern);
      assert.equal(v.signed, Number(BigInt.asIntN(w, BigInt(pattern))));
      assert.equal(Number.parseInt(v.binary, 2), pattern);
      assert.equal(Number.parseInt(v.hexadecimal, 16), pattern);
      assert.equal(v.binary.length, w);
      count++;
    }
  }
  assert.equal(count, 65808);
});

test("both modular steps and independent signed/unsigned boundary flags match every pattern", () => {
  for (const w of WIDTHS) {
    const n = 1 << w;
    const max = BigInt(n / 2 - 1);
    const min = BigInt(-n / 2);
    for (let pattern = 0; pattern < n; pattern++) {
      const v = BigInt(pattern);
      for (const delta of [-1, 1]) {
        const d = BigInt(delta);
        const r = step(w, pattern, delta);
        const unsignedSum = v + d;
        const signedSum = BigInt.asIntN(w, v) + d;
        assert.equal(r.next, Number(BigInt.asUintN(w, unsignedSum)));
        assert.equal(r.after.signed, Number(BigInt.asIntN(w, signedSum)));
        assert.equal(r.unsignedWrap, unsignedSum < 0n || unsignedSum >= BigInt(n));
        assert.equal(r.signedBoundary, signedSum < min || signedSum > max);
      }
    }
  }
});

test("all available bits are individually flippable and two toggles restore the pattern", () => {
  for (const w of WIDTHS) {
    const p = preset(w, "tmax");
    for (let bit = 0; bit < w; bit++) {
      assert.equal(toggle(w, p, bit), p ^ (1 << bit));
      assert.equal(toggle(w, toggle(w, p, bit), bit), p);
    }
  }
});

test("resizing keeps low bits and zero-fills new high bits rather than sign-extending", () => {
  assert.equal(resize(4, 8, 9), 9);
  assert.equal(interpret(8, resize(4, 8, 9)).signed, 9);
  assert.equal(resize(16, 4, 0xA5C3), 3);
  assert.equal(resize(16, 8, 0xA5C3), 0xC3);
  assert.equal(resize(8, 16, 255), 255);
});

test("rejects widths, indices, boundary identifiers and inputs outside the supported model", () => {
  assert.throws(() => interpret(32, 7), RangeError);
  assert.throws(() => interpret(4, -1), RangeError);
  assert.throws(() => interpret(8, 256), RangeError);
  assert.throws(() => interpret(8, 2.5), RangeError);
  assert.throws(() => toggle(8, 0, 8), RangeError);
  assert.throws(() => preset(8, "not-a-preset"), RangeError);
  assert.throws(() => step(8, 1, 2), RangeError);
});
