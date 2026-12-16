const cmpBlocks = {
  test: [260, 30, "Compare"],
  yes: [128, 132, "Return 1"],
  no: [392, 132, "Return 0"],
  done: [260, 218, "Caller"],
};
const cmpEdges = [
  ["test","yes","M235 52 L148 109","taken",158,74],
  ["test","no", "M285 52 L372 109","fall through",364,74],
  ["yes","done","M150 154 L235 197","ret",176,187],
  ["no","done", "M370 154 L285 197","ret",345,187],
];
const compare = (p, unsigned) => ({
  source: unsigned
    ? "int unsigned_less(uint32_t a, uint32_t b) {\n    return a < b;\n}"
    : "int signed_less(int32_t a, int32_t b) {\n    return a < b;\n}",
  title: unsigned ? "Unsigned comparison" : "Signed comparison",
  blocks:cmpBlocks, edges:cmpEdges,
  operations: [
    ["cf_" + (unsigned ? "unsigned" : "signed"), "test", "cmpl %esi, %edi", "Set flags from a − b without storing the subtraction."],
    [p+"_branch", "test", (unsigned ? "jb " : "jl ") + p+"_true",
      unsigned ? "Below is unsigned: jump if CF = 1 (a borrow)." : "Less is signed: jump if SF ≠ OF (sign corrected for overflow)."],
    [p+"_false", "no", "movl $0, %eax", "Write the false result. MOV leaves condition flags unchanged."],
    [p+"_ret_f", "no", "ret", "Return to the caller with 0 in %eax."],
    [p+"_true", "yes", "movl $1, %eax", "Write the true result. MOV leaves condition flags unchanged."],
    [p+"_ret_t", "yes", "ret", "Return to the caller with 1 in %eax."],
  ],
  cases: ["2 vs 5","2 vs 2","−1 vs 1 (bit pattern)","INT_MIN vs 1 (bit pattern)","0 vs −1 (bit pattern)"],
  signed:!unsigned,
});

export const programs = {s:compare("s",false),u:compare("u",true),l:{
  source:"uint32_t count_up(uint32_t limit) {\n    uint32_t i = 0;\n    while (i < limit) {\n        ++i;\n    }\n    return i;\n}",
  title:"Counted loop",
  blocks:{init:[260,26,"Set i = 0"],test:[260,89,"Test bound"],body:[118,162,"Increment"],exit:[402,162,"Return i"],done:[402,226,"Caller"]},
  edges:[
    ["init","test","M260 48V66","",0,0],
    ["test","body","M220 109 L147 139","fall through",142,114],
    ["test","exit","M300 109 L374 139","taken",376,114],
    ["body","test","M80 140 Q12 65 198 82","back edge",95,68],
    ["exit","done","M402 184V203","ret",432,197],
  ],
  operations:[
    ["cf_loop","init","xorl %eax, %eax","Initialize i to 0 in %eax. XOR sets ZF and clears CF and OF."],
    ["l_test","test","cmpl %edi, %eax","Compare i with limit via i − limit. The subtraction is not stored."],
    ["l_branch","test","jae l_exit","Jump to the exit if i ≥ limit (unsigned CF = 0). Otherwise fall through to the loop body."],
    ["l_body","body","addl $1, %eax","Increment i; ADD also updates the condition flags."],
    ["l_repeat","body","jmp l_test","Unconditionally return to the test, which will replace the condition flags."],
    ["l_exit","exit","ret","Return the final count to the caller in %eax."],
  ],
  cases:["limit = 0","limit = 1","limit = 3"],
}};

export function viewStep(trace, index) {
  const i = Math.max(0,Math.min(trace.length - 1,index));
  return {index:i, current:trace[i], prior:i > 0 ? trace[i-1] : null,
    next:i < trace.length - 1 ? trace[i+1] : null};
}
