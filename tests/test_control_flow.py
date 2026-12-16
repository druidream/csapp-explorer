import itertools
import json
from pathlib import Path
import platform
import re
import subprocess
import unittest
from control_capture import ROOT, TRACE, PAIRS, LIMITS, capture, compile_native, run

MASK = (1 << 32) - 1
SIGN = 1 << 31


def signed(n):
    return n if n < SIGN else n - (1 << 32)


def value_flags(n):
    return (0x80 if n & SIGN else 0) | (0x40 if n == 0 else 0)


def subtraction(a,b):
    result = (a-b) & MASK
    overflow = not -(1 << 31) <= signed(a)-signed(b) < (1 << 31)
    return value_flags(result) | int(a<b) | (0x800 if overflow else 0)


def reference(mode,a,b=0):
    def f(pc, ax, flags):
        return [pc,ax,a,b,flags]
    if mode != "l":
        flags = subtraction(a,b)
        truth = signed(a)<signed(b) if mode=="s" else a<b
        start = "cf_signed" if mode=="s" else "cf_unsigned"
        return [f(start,0,64),f(mode+"_branch",0,flags),
                f(mode+("_true" if truth else "_false"),0,flags),
                f(mode+("_ret_t" if truth else "_ret_f"),int(truth),flags),
                f("cf_finished",int(truth),flags)]
    frames = [f("cf_loop",0,64)]
    for n in range(a + 1):
        flags = subtraction(n,a)
        frames += [f("l_test",n,value_flags(n)),f("l_branch",n,flags)]
        if n < a:
            frames += [f("l_body",n,flags),f("l_repeat",n+1,value_flags(n+1))]
        else:
            frames += [f("l_exit",n,flags),f("cf_finished",n,flags)]
    return frames


NODE = r"""
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const dir = "site/explorations/control-flow/";
const source = readFileSync(dir+"programs.js");
const {programs,viewStep} = await import("data:text/javascript;base64,"+source.toString("base64"));
const traces = JSON.parse(readFileSync(dir+"trace.json"));
let traversed = 0;
const sourceByPc = {};
for (const [id, program] of Object.entries(programs)) {
  for (const [pc,,asm] of program.operations) sourceByPc[pc] = asm;
  for (const trace of traces[id]) {
    const byPc = new Map(program.operations.map(o=>[o[0],o[1]]));
    byPc.set("cf_finished","done");
    const graph = new Set(program.edges.map(([a,b])=>a+":"+b));
    const forward = [];
    let state = viewStep(trace,-20);
    assert.equal(state.prior,null);
    while (true) {
      forward.push(state.current);
      const from=byPc.get(state.current[0]);
      assert.ok(from);
      if(state.next===null) break;
      const to=byPc.get(state.next[0]);
      assert.ok(to===from||graph.has(from+":"+to),from+":"+to);
      state=viewStep(trace,state.index+1);
    }
    assert.deepEqual(viewStep(trace,trace.length+42),state);
    for (let i=trace.length-1; i>=0; i--) {
      assert.equal(state.index,i);
      assert.deepEqual(state.current,forward[i]);
      assert.deepEqual(state.prior,i===0?null:forward[i-1]);
      state=viewStep(trace,state.index-1);
    }
    traversed+=forward.length;
  }
}
console.log(JSON.stringify({traversed,sourceByPc,sources:Object.values(programs).map(p=>p.source)}));
"""


class ControlFlowTests(unittest.TestCase):
    def test_checked_in_trace_against_independent_arithmetic_and_control_flow(self):
        traces = json.loads(TRACE.read_text())
        expected = {**{m:[reference(m,a,b) for a,b in PAIRS] for m in ("s","u")},
                    "l":[reference("l",n) for n in LIMITS]}
        self.assertEqual(traces,expected)
        for i,(a,b) in enumerate(PAIRS):
            self.assertEqual(traces["s"][i][1][4],traces["u"][i][1][4])
        self.assertEqual([traces[m][3][2][0] for m in ("s","u")],["s_true","u_false"])
        self.assertEqual(traces["s"][3][1][4],0x800)

    @classmethod
    def setUpClass(cls):
        cls.browser=json.loads(subprocess.check_output(["node","--input-type=module","-e",NODE],
                                                        cwd=ROOT,text=True,timeout=20))

    def test_browser_reverses_every_step_and_edges_match_cfg(self):
        self.assertEqual(self.browser["traversed"],81)
        c=(ROOT/"tests/native/control_reference.c").read_text()
        for source in self.browser["sources"]:
            self.assertIn(source,c)

    @unittest.skipUnless(platform.system()=="Linux" and platform.machine()=="x86_64","Linux x86-64 native trace")
    def test_fresh_cpu_execution_and_disassembly(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            exe=Path(tmp)/"control"
            compile_native(exe)
            self.assertEqual(capture(exe),json.loads(TRACE.read_text()))
            for mode in ("s","u"):
                inputs=[0,1,2,SIGN-1,SIGN,SIGN+1,MASK]
                for a,b in itertools.product(inputs,repeat=2):
                    self.assertEqual(run(exe,mode,a,b),reference(mode,a,b),(mode,a,b))
            for a in range(21):
                self.assertEqual(run(exe,"l",a),reference("l",a),a)
            objdump=subprocess.check_output(["objdump","-d","--no-show-raw-insn",str(exe)],text=True)
        for pc,asm in self.browser["sourceByPc"].items():
            with self.subTest(pc=pc):
                match=re.search(r"<"+pc+r">:\n\s*[0-9a-f]+:\s+([^\n]+)",objdump)
                self.assertIsNotNone(match)
                expected=re.sub(r"^(cmp|mov|xor|add)l\b",r"\1",asm.replace(", ",","))
                dis=" ".join(match[1].split())
                dis=re.sub(r"\b[0-9a-f]+ <([a-z_]+)>",r"\1",dis)
                dis=re.sub(r"\$0x([01])\b",r"$\1",dis)
                self.assertEqual(dis,expected)
