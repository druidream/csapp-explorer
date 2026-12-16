import itertools
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = (
    (("tag", "uint8_t"), ("value", "uint64_t"), ("flags", "uint8_t"), ("count", "uint32_t")),
    (("status", "uint8_t"), ("total", "uint32_t"), ("rate", "uint16_t")),
)
ORDERS = [p for group in SPEC for p in itertools.permutations(group)]
NODE = r"""
import { readFileSync } from "node:fs";
const src = readFileSync("site/explorations/memory-layout/model.js");
const {examples, layout} = await import("data:text/javascript;base64," + src.toString("base64"));
const declarations = JSON.parse(readFileSync(0, "utf8"));
const results = declarations.map(fields => layout(fields.map(([name,type]) => ({name,type}))));
const rejected = [[], [{name:"a",type:"toString"}], [{name:"4",type:"uint8_t"}],
  [{name:"a",type:"uint8_t"},{name:"a",type:"uint16_t"}]].map(fields => {
    try {layout(fields); return false;} catch (e) {return e instanceof RangeError;}
});
process.stdout.write(JSON.stringify({examples,results,rejected}));
"""


class MemoryLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        proc = subprocess.run(["node","--input-type=module","-e",NODE],
                              cwd=ROOT, input=json.dumps(ORDERS), text=True,
                              capture_output=True, check=True, timeout=20)
        cls.response = json.loads(proc.stdout)
        cls.layouts = cls.response["results"]

    def test_models_match_public_examples_and_reject_unsupported_declarations(self):
        self.assertEqual([tuple((x["name"], x["type"]) for x in e["fields"])
                          for e in self.response["examples"]], list(SPEC))
        self.assertEqual(self.response["rejected"], [True] * 4)

    def test_record_24_to_16_bytes_but_retains_necessary_tail_padding(self):
        by_order = {tuple(name for name, _ in fields): got for fields, got in zip(ORDERS, self.layouts)}
        loose = by_order[("tag","value","flags","count")]
        tight = by_order[("value","count","tag","flags")]
        for model, size, internal, tail in [(loose,24,10,0),(tight,16,0,2)]:
            self.assertEqual((model["size"], model["alignment"], model["stride"]), (size,8,size))
            self.assertEqual((model["payload"], model["internalPadding"], model["tailPadding"]),
                             (14,internal,tail))

    @unittest.skipUnless(platform.system() == "Linux" and platform.machine() == "x86_64",
                         "Native verification runs on Linux x86-64 System V")
    def test_all_orders_against_native_c_compiler_and_actual_array_addresses(self):
        src = ["#include <stddef.h>", "#include <stdio.h>", "#include <stdint.h>",
               "#include <inttypes.h>", "#include <limits.h>",
               '_Static_assert(CHAR_BIT == 8 && sizeof(long) == 8 && sizeof(void*) == 8, "expected LP64");']
        for i, fields in enumerate(ORDERS):
            src.append(f"struct S{i} {{" + "".join(f"{typ} {name};" for name,typ in fields) + "};")
        src.append("int main(void) {")
        for i, fields in enumerate(ORDERS):
            src += [f"struct S{i} a{i}[2];",
                    f'printf("%zu %zu %" PRIuPTR, sizeof(struct S{i}), _Alignof(struct S{i}), '
                    f'(uintptr_t)&a{i}[1] - (uintptr_t)&a{i}[0]);']
            for name, typ in fields:
                src.append(f'printf(" %zu %zu %zu", offsetof(struct S{i},{name}), '
                           f'sizeof a{i}[0].{name}, _Alignof({typ}));')
            src.append('puts("");')
        src.append("return 0;}")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            source, exe = path/"verify.c", path/"verify"
            source.write_text("\n".join(src), encoding="ascii")
            subprocess.run(["cc","-std=c11","-pedantic","-Wall","-Wextra","-Werror",
                            str(source),"-o",str(exe)], check=True, timeout=25)
            report = subprocess.check_output([str(exe)], text=True, timeout=10).splitlines()
        self.assertEqual(len(report), 30)
        for order, actual, row in zip(ORDERS, self.layouts, report):
            with self.subTest(order=order):
                size, alignment, stride, *slots = map(int, row.split())
                self.assertEqual((actual["size"],actual["alignment"],actual["stride"]),
                                 (size,alignment,stride))
                last = 0
                occupancy = []
                for (name, typ), field, i in zip(order, actual["members"], range(0,len(slots),3)):
                    offset, width, member_align = slots[i:i + 3]
                    self.assertEqual(field, {"name":name, "type":typ, "offset":offset,
                        "size":width, "alignment":member_align, "paddingBefore":offset-last})
                    occupancy.extend({"kind":"internal","before":name} for _ in range(offset-last))
                    occupancy.extend({"kind":"field","name":name,"index":j} for j in range(width))
                    last = offset + width
                occupancy.extend({"kind":"tail"} for _ in range(size-last))
                self.assertEqual(actual["bytes"], occupancy)
                self.assertEqual(actual["payload"], sum(slots[1::3]))
                self.assertEqual(actual["tailPadding"],size-last)
                self.assertEqual(actual["internalPadding"],size - actual["tailPadding"] - actual["payload"])
