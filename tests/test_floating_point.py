from decimal import Decimal
from pathlib import Path
import json
import math
import struct
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
ORACLE_RUNNER = r"""
import {readFile} from "node:fs/promises";
const src = await readFile("site/explorations/floating-point/model.js");
const modelId = "data:text/javascript;base64," + src.toString("base64");
const {decode, display, adjacent, gap, midpointDecimal} = await import(modelId);
const lineSrc = (await readFile("site/explorations/floating-point/line.js", "utf8")).replace("./model.js", modelId);
const {localLine,gapPosition,tickLabel} = await import("data:text/javascript;base64," + Buffer.from(lineSrc).toString("base64"));
const rows = [];
for (let bits = 0; bits <= 0xFFFF; bits++) {
  const d = decode(bits), prev = adjacent(bits, -1), next = adjacent(bits, 1);
  rows.push([d.kind, d.sign, display(d), prev, next,
    prev === null ? null : gap(prev, bits),
    next === null ? null : gap(bits, next),
    next === null ? null : midpointDecimal(bits, next)]);
}
const charts = rows.map((row, bits) => [localLine(bits),
  gapPosition(row[5]),gapPosition(row[6])]);
const labels = [0, 1, -1, 1024, 1025, 2 ** 24, 1025 * 2 ** 14, 1025 * 2 ** 24].map(tickLabel);
process.stdout.write(JSON.stringify({rows, charts, labels}));
"""


def reference_class(x):
    if math.isnan(x):
        return "NaN"
    if math.isinf(x):
        return "Infinity"
    if x == 0:
        return "Zero"
    return "Subnormal" if abs(x) < 2.0 ** -14 else "Normal"


def bits_of(x, from_value=None):
    if x == 0 and from_value is not None:
        # The two zero encodings are one position on the real line. Preserve
        # the sign when arriving at zero from a nonzero neighbor.
        x = math.copysign(0.0, from_value)
    return int.from_bytes(struct.pack(">e", x), "big")


class FloatingPointOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", ORACLE_RUNNER], cwd=ROOT,
            capture_output=True, text=True, check=False, timeout=30,
        )
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        raw = json.loads(proc.stdout)
        cls.actual, cls.charts, cls.labels = raw["rows"], raw["charts"], raw["labels"]
        cls.values = [v[0] for v in struct.iter_unpack(">e", bytes(
            b for i in range(65536) for b in (i >> 8, i & 255)
        ))]
        cls.ordered = sorted({x for x in cls.values if not math.isnan(x)})
        cls.positions = {v: i for i, v in enumerate(cls.ordered)}

    def test_all_encodings_against_python_binary16(self):
        self.assertEqual(len(self.actual), 65536)
        counts = {}
        for bits, x in enumerate(self.values):
            kind, sign, label, *_ = self.actual[bits]
            self.assertEqual(kind, reference_class(x), hex(bits))
            self.assertEqual(sign, bits >> 15, hex(bits))
            counts[kind] = counts.get(kind, 0) + 1
            if kind == "Zero":
                self.assertEqual(label, "−0" if math.copysign(1, x) < 0 else "+0", hex(bits))
            elif kind == "Infinity":
                self.assertEqual(label, "−∞" if x < 0 else "+∞", hex(bits))
            elif kind == "NaN":
                self.assertEqual(label, "NaN", hex(bits))
            else:
                self.assertEqual(Decimal(label.replace("−", "-")), Decimal.from_float(x), hex(bits))
        self.assertEqual(counts, {"Zero":2,"Subnormal":2046,"Normal":61440,"Infinity":2,"NaN":2046})

    def test_neighbors_gaps_and_midpoints_for_every_encoding(self):
        for bits, x in enumerate(self.values):
            prev, nxt, low_gap, high_gap, middle = self.actual[bits][3:]
            if math.isnan(x):
                self.assertEqual((prev,nxt,low_gap,high_gap,middle), (None,)*5, hex(bits))
                continue
            i = self.positions[x]
            left = self.ordered[i-1] if i else None
            right = self.ordered[i+1] if i+1 < len(self.ordered) else None
            expected_prev = None if left is None else bits_of(left, x)
            expected_next = None if right is None else bits_of(right, x)
            self.assertEqual((prev,nxt),(expected_prev,expected_next), hex(bits))
            lg = None if left is None or not (math.isfinite(left) and math.isfinite(x)) else int((x-left)*2**24)
            hg = None if right is None or not (math.isfinite(right) and math.isfinite(x)) else int((right-x)*2**24)
            self.assertEqual((low_gap,high_gap),(lg,hg),hex(bits))
            expected_mid = None if hg is None else Decimal.from_float((x+right)/2)
            got_mid = None if middle is None else Decimal(middle.replace("−", "-"))
            self.assertEqual(got_mid,expected_mid,hex(bits))

    def test_high_value_exponent_and_zero_boundary_examples(self):
        for bits, prev, nxt, lg, hg in [
            (0x3C00,0x3BFF,0x3C01,8192,16384), # 1
            (0x6400,0x63FF,0x6401,8388608,16777216), # 1024
            (0x0400,0x03FF,0x0401,1,1), # smallest normal
            (0x0000,0x8001,0x0001,1,1), # positive zero
            (0x8000,0x8001,0x0001,1,1), # negative zero
            (0x0001,0x0000,0x0002,1,1), # approach +0
            (0x8001,0x8002,0x8000,1,1), # approach -0
            (0x7BFF,0x7BFE,0x7C00,536870912,None), # max finite to infinity
            (0xFC00,None,0xFBFF,None,None), # negative infinity
        ]:
            with self.subTest(hex=hex(bits)):
                self.assertEqual(self.actual[bits][3:7], [prev,nxt,lg,hg])

    def test_scaled_coordinates_and_absolute_gaps_for_every_encoding(self):
        for bits, x in enumerate(self.values):
            points, left, right = self.charts[bits]
            if not math.isfinite(x):
                self.assertEqual((points, left, right), ([], None, None), hex(bits))
                continue
            i = self.positions[x]
            neighbors = [(role, self.ordered[i + delta]) for role, delta in
                         (("previous", -1), ("current", 0), ("next", 1))
                         if math.isfinite(self.ordered[i + delta])]
            ticks = [int(v * 2**24) for _, v in neighbors]
            lo, hi = min(ticks), max(ticks)
            self.assertEqual(points, [{"role": role, "kind": reference_class(v), "ticks": t,
                             "offset": t - lo, "span": hi - lo}
                             for (role, v), t in zip(neighbors, ticks)], hex(bits))
            target = int(x * 2**24)
            for actual, distance in ((left, target - lo), (right, hi - target)):
                if distance == 0:
                    self.assertIsNone(actual, hex(bits))
                else:
                    self.assertAlmostEqual(actual, math.log2(distance)/29, places=14, msg=hex(bits))

    def test_chart_shows_seams_without_distorting_or_inventing_distances(self):
        for bits in (0x3c00, 0x4000, 0x6400):
            points = self.charts[bits][0]
            self.assertEqual(3*points[1]["offset"], points[1]["span"])
        self.assertAlmostEqual((self.charts[0x6400][2]-self.charts[0x3c00][2])*29, 10)
        for bits in (0x0400, 0x03ff, 0x0000, 0x8000):
            self.assertEqual([0, 1, 2], [p["offset"] for p in self.charts[bits][0]])
        self.assertEqual(self.charts[0x8000], self.charts[0x0000])
        self.assertEqual(["0", "≈5.96046e−8", "≈−5.96046e−8", "≈6.10352e−5",
                          "≈6.10948e−5", "1", "1.0009765625", "1025"],
                         self.labels)
