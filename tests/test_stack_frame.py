import json
import platform
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "tests/native"
SITE = ROOT / "site/explorations/stack-frame"
ORDER = ["caller_push", "caller_frame", "caller_arg", "caller_call", "callee_push",
         "callee_frame", "callee_add", "callee_pop", "callee_ret", "caller_resume",
         "caller_ret", "runner_return"]


class StackFrameChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states = json.loads((SITE / "trace.json").read_text(encoding="utf-8"))

    def test_complete_register_and_stack_history(self):
        states = self.states
        self.assertEqual([f["pc"] for f in states], ORDER)
        self.assertEqual([f["rsp"] for f in states], [0,-8,-8,-8,-16,-24,-24,-24,-16,-8,0,8])
        self.assertEqual([f["rbp"] for f in states], [None,None,-8,-8,-8,-8,-24,-24,-8,-8,None,None])
        self.assertEqual([f["rdi"] for f in states], [0]*3+[41]*9)
        self.assertEqual([f["rax"] for f in states], [0]*7+[42]*5)
        for i, frame in enumerate(states):
            with self.subTest(i=i, pc=frame["pc"]):
                self.assertEqual(frame["slots"], [
                    "runner_return", "zero" if i>=1 else "unused",
                    "caller_resume" if i>=4 else "unused", "frame:-8" if i>=5 else "unused",
                ])
        self.assertEqual((states[3]["rsp"]+8)%16,0, "Call-site alignment with S mod 16 = 8")
        self.assertEqual((states[4]["rsp"]+8)%16,8, "Callee entered with %rsp + 8 aligned")

    def test_call_and_return_follow_the_actual_stack_word(self):
        call, entered, before_ret, resumed = [self.states[i] for i in (3,4,8,9)]
        self.assertEqual(entered["rsp"],call["rsp"]-8)
        self.assertEqual(entered["slots"][2],"caller_resume")
        return_slot = -before_ret["rsp"]//8
        self.assertEqual(resumed["pc"],before_ret["slots"][return_slot])
        self.assertEqual(resumed["rsp"],before_ret["rsp"]+8)
        self.assertEqual(resumed["slots"],before_ret["slots"],"ret does not wipe bytes")
        self.assertEqual(self.states[-1]["pc"],self.states[-2]["slots"][0])

    def test_browser_listing_matches_assembled_teaching_source(self):
        source = NATIVE.joinpath("stack_sequence.S").read_text(encoding="utf-8")
        proc = subprocess.run(
            ["node","--input-type=module","-e",
             """import {readFile} from 'node:fs/promises';
const src=await readFile('site/explorations/stack-frame/model.js');
const m=await import('data:text/javascript;base64,'+src.toString('base64'));
console.log(JSON.stringify(m.listing));"""], cwd=ROOT, capture_output=True, text=True, timeout=20, check=True,
        )
        listing = json.loads(proc.stdout)
        self.assertEqual({i["pc"] for i in listing},set(ORDER))
        for row in listing:
            label = row["pc"]
            if label == "runner_return":
                continue
            actual = re.search(r"^"+label+r":\n[ \t]+([^\n]+)",source,re.M)[1]
            self.assertEqual(row["line"].replace("call add_one","call callee_push"),actual,label)

    def test_browser_step_bounds_and_changed_words(self):
        subprocess.run(
            ["node","--input-type=module","-e",
             """import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const src=await readFile('site/explorations/stack-frame/model.js');
const {movedTraceIndex,changedState}=await import('data:text/javascript;base64,'+src.toString('base64'));
const states=JSON.parse(await readFile('site/explorations/stack-frame/trace.json','utf8'));
const n=states.length;
assert.equal(movedTraceIndex(0,-1,n),0);
assert.equal(movedTraceIndex(n-1,1,n),n-1);
let i=0;
for(let k=1;k<n;k++) {i=movedTraceIndex(i,1,n);assert.equal(i,k);}
for(let k=n-2;k>=0;k--) {i=movedTraceIndex(i,-1,n);assert.equal(i,k);}
const call=changedState(states[3],states[4]), ret=changedState(states[8],states[9]);
assert.deepEqual([...call.registers],['pc','rsp']);
assert.equal(call.slots[2].wordChanged,true);
assert.equal(ret.slots[2].wordChanged,false);
assert.equal(ret.slots[2].activityChanged,true);
assert.equal(ret.slots[2].pointerChanged,true);
assert.deepEqual([...changedState(states[9],states[8]).registers],['pc','rsp']);
"""],cwd=ROOT,timeout=20,check=True,
        )

    @unittest.skipUnless(platform.system()=="Linux" and platform.machine() in {"x86_64","AMD64"},
                         "The independent hardware capture uses Linux x86-64 signal contexts.")
    def test_every_snapshot_matches_a_fresh_hardware_capture(self):
        self.assertIsNotNone(shutil.which("cc"),"Linux x86-64 native test requires a C compiler")
        self.assertIsNotNone(shutil.which("objdump"),"Linux x86-64 native test requires binutils")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp)/"capture"
            subprocess.run(["cc","-std=c11","-O2","-Wall","-Wextra","-Werror","-fno-pie","-no-pie",
                            str(NATIVE/"capture_stack.c"),str(NATIVE/"stack_sequence.S"),"-o",str(binary)],
                           cwd=ROOT, capture_output=True, text=True, check=True, timeout=20)
            native = subprocess.run([str(binary)], capture_output=True, text=True, check=True, timeout=5)
            self.assertEqual(json.loads(native.stdout),self.states)
            dump = subprocess.check_output(["objdump","-d",str(binary)],text=True,timeout=10)
            for label in ORDER:
                self.assertIn(f"<{label}>:",dump)
            call = re.search(r"<caller_call>:\n\s*([0-9a-f]+):\s+e8\s+((?:[0-9a-f]{2}\s+){4})\s*call\s+([0-9a-f]+)\s+<callee_push>",dump)
            self.assertIsNotNone(call)
            resume = re.search(r"^([0-9a-f]+) <caller_resume>:",dump,re.M)
            self.assertEqual(int(resume[1],16),int(call[1],16)+5)
            for label in ("callee_ret","caller_ret"):
                self.assertRegex(dump,rf"<{label}>:\n\s*[0-9a-f]+:\s+c3\s+ret")


if __name__ == "__main__":
    unittest.main()
