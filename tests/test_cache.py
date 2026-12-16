"""Independent history-based reference for the browser's small read-only cache."""
import itertools
import json
from pathlib import Path
import random
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = [(c,b,w) for c in (16,32,64) for b in (4,8,16) for w in (1,2,4) if w*b <= c]
SELECT_TRACES = [
    tuple(4*(4*r+c) for r in range(4) for c in range(4)),
    tuple(4*(4*r+c) for c in range(4) for r in range(4)),
    (0,32,0,32,0,32),
]
NODE = r"""
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const src=readFileSync("site/explorations/cache/model.js");
const {decodeAddress,geometry,simulate,stepIndex,traceFor,waysFor}=await import("data:text/javascript;base64,"+src.toString("base64"));
const {cases,configs}=JSON.parse(readFileSync(0,"utf8"));
const config=([capacity,blockSize,ways])=>({capacity,blockSize,ways});
function encode(t) {
  return [t.hits,t.misses,t.evictions,t.compulsory,t.capacity,t.conflict];
}
function snapshot(frame) {
  const a=frame.access;
  return [a?[a.hit,a.reason,a.evicted,a.referenceHit,a.way]:null,
    frame.sets.map(s=>s.map(line=>line?.block??null)),encode(frame.totals)];
}
const result=cases.map(([g,trace])=>simulate(config(g),trace).frames.map(snapshot));
const addresses=configs.map(c=>{
  const g=geometry(config(c));
  return [g.lineCount,g.setCount,g.tagBits,g.indexBits,g.offsetBits,Array.from({length:256},(_,a)=>{
    const f=decodeAddress(g,a); return [f.block,f.set,f.tag,f.offset,f.start,f.end];
  })];
});
const traces=["rows","columns","conflict"].map(mode=>traceFor(mode).map(x=>x.address));
for (const trace of traces) {
  const {frames}=simulate({capacity:32,blockSize:16,ways:1},trace);
  const first=JSON.stringify(snapshot(frames[0]));
  let index=0;
  const replay=[];
  do { replay.push(snapshot(frames[index])); index=stepIndex(frames.length,index,1); } while (replay.length<frames.length);
  assert.equal(stepIndex(frames.length,index,1),index);
  for (let i=frames.length-1;i>=0;i--) {
    assert.equal(i,index);
    assert.deepEqual(snapshot(frames[index]),replay[i]);
    index=stepIndex(frames.length,index,-1);
  }
  assert.equal(index,0);
  assert.equal(JSON.stringify(snapshot(frames[0])),first);
}
const g=geometry({capacity:16,blockSize:16,ways:1});
for(const x of [-1,256,3.1,NaN,"0"]) assert.throws(()=>decodeAddress(g,x),RangeError);
for(const c of [{capacity:48,blockSize:16,ways:1},{capacity:16,blockSize:3,ways:1},{capacity:16,blockSize:16,ways:2}]) {
  assert.throws(()=>geometry(c),RangeError);
}
assert.throws(()=>simulate(g,Array(65).fill(0)),RangeError);
assert.throws(()=>traceFor("other"),RangeError);
assert.throws(()=>stepIndex(0,0,1),RangeError);
assert.deepEqual(waysFor(16,16),[1]);
console.log(JSON.stringify({result,addresses,traces}));
"""


def reference(config, trace):
    capacity,width,ways=config
    line_count=capacity//width
    set_count=line_count//ways
    # Each line holds its aligned byte base, not decoded tag or mutable age.
    occupancy=[[None for _ in range(ways)] for _ in range(set_count)]
    prefix=[]
    totals=[0]*6

    def frame(access):
        return [access,[[None if line is None else line//width for line in row] for row in occupancy],
                list(totals)]

    out=[frame(None)]
    for address in trace:
        base=address-address%width
        target=(base//width)%set_count
        candidates=occupancy[target]
        evicted=None
        shadow=[]
        for previous in reversed(prefix):
            if previous not in shadow:
                shadow.append(previous)
                if len(shadow)==line_count:
                    break
        shadow_hit=base in shadow
        hit=base in candidates
        if hit:
            way=candidates.index(base)
            totals[0]+=1
            cause=None
        else:
            totals[1]+=1
            if base not in prefix:
                cause="compulsory"; totals[3]+=1
            elif shadow_hit:
                cause="conflict"; totals[5]+=1
            else:
                cause="capacity"; totals[4]+=1
            if None in candidates:
                way=candidates.index(None)
            else:
                past=list(reversed(prefix))
                way=max(range(ways),key=lambda i:past.index(candidates[i]))
                evicted=candidates[way]//width
                totals[2]+=1
            candidates[way]=base
        prefix.append(base)
        out.append(frame([hit,cause,evicted,shadow_hit,way]))
    return out


class CacheExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng=random.Random(0xcaf3)
        exhaustive=list(itertools.chain.from_iterable(
            itertools.product((0,4,16,32),repeat=n) for n in range(5)))
        variants=[tuple(rng.randrange(64)*4 for _ in range(rng.randrange(1,33))) for _ in range(24)]
        cls.cases=[(g,t) for g in CONFIGS for t in exhaustive+SELECT_TRACES+variants]
        r=subprocess.run(["node","--input-type=module","-e",NODE],cwd=ROOT,input=json.dumps(
            {"cases":cls.cases,"configs":CONFIGS}),text=True,capture_output=True,check=True,timeout=35)
        cls.output=json.loads(r.stdout)

    def test_reference_matches_every_sampled_state_and_classification(self):
        self.assertEqual(len(self.output["result"]),len(self.cases))
        for (g,t),actual in zip(self.cases,self.output["result"]):
            self.assertEqual(actual,reference(g,t),(g,t))

    def test_address_bits_for_every_address_and_allowed_geometry(self):
        for (capacity,width,ways),(lines,sets,t,i,b,fields) in zip(CONFIGS,self.output["addresses"]):
            self.assertEqual(lines,capacity//width)
            self.assertEqual(2**i,sets)
            self.assertEqual(sets,capacity//width//ways)
            self.assertEqual(2**b,width)
            self.assertEqual(t+i+b,8)
            self.assertEqual(len(fields),256)
            for a,(block,index,tag,offset,start,end) in enumerate(fields):
                binary=f"{a:08b}"
                self.assertEqual((tag,index,offset),(int(binary[:t],2),int(binary[t:t+i] or "0",2),int(binary[-b:],2)))
                self.assertEqual(start,a-offset)
                self.assertEqual(end,start+width-1)
                self.assertEqual(block*width,start)

    def test_matrix_and_conflict_details(self):
        self.assertEqual(self.output["traces"],[list(t) for t in SELECT_TRACES])
        def totals(g,t):
            return self.output["result"][self.cases.index((g,t))][-1][2]
        g=(32,16,1)
        self.assertEqual(totals(g,SELECT_TRACES[0]),[12,4,2,4,0,0])
        self.assertEqual(totals(g,SELECT_TRACES[1]),[0,16,14,4,12,0])
        self.assertEqual(totals(g,SELECT_TRACES[2]),[0,6,5,2,0,4])
        self.assertEqual(totals((32,16,2),SELECT_TRACES[2]),[4,2,0,2,0,0])
        self.assertEqual(totals((64,16,1),SELECT_TRACES[1]),[12,4,0,4,0,0])
