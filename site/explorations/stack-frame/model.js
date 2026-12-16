// Display transcription of the original fixed fixture in tests/native/stack_sequence.S.
// No assembler, instruction interpreter or user-supplied machine code is used.
export const listing = [
  {pc:"caller_push", line:"pushq %rbp", fn:"caller", note:"The caller saves the old frame pointer. The stack grows toward lower addresses: %rsp decreases by 8."},
  {pc:"caller_frame", line:"movq %rsp, %rbp", fn:"caller", note:"The caller uses the current stack pointer as a frame pointer. The stack itself does not move."},
  {pc:"caller_arg", line:"movl $41, %edi", fn:"caller", note:"The caller sets the first integer argument to 41. Writing %edi also clears the high half of %rdi."},
  {pc:"caller_call", line:"call add_one", fn:"caller", note:"The call pushes the address of the following popq at caller_resume, subtracts 8 from %rsp, and transfers control to add_one."},
  {pc:"caller_resume", line:"popq %rbp", fn:"caller", note:"Back in the caller, pop restores the old frame pointer and adds 8 to %rsp."},
  {pc:"caller_ret", line:"retq", fn:"caller", note:"The caller returns to its runner. %rax still holds 42 and the return address is no longer on the active stack."},
  {pc:"callee_push", line:"pushq %rbp", fn:"add_one", note:"The callee saves the caller’s frame pointer on the stack before changing %rbp."},
  {pc:"callee_frame", line:"movq %rsp, %rbp", fn:"add_one", note:"The callee sets its frame pointer to its saved %rbp slot. No new stack word is pushed by this move."},
  {pc:"callee_add", line:"leal 1(%rdi), %eax", fn:"add_one", note:"The callee computes 41 + 1 in %eax. This lea performs arithmetic; it does not read memory. %rax holds the zero-extended result, 42."},
  {pc:"callee_pop", line:"popq %rbp", fn:"add_one", note:"The callee restores the caller’s frame pointer. %rsp now points to the return address pushed by call."},
  {pc:"callee_ret", line:"retq", fn:"add_one", note:"ret reads caller_resume from the top of the stack, adds 8 to %rsp, and resumes at the caller’s next instruction. The old bytes are still visible below %rsp."},
  {pc:"runner_return", line:"Execution resumes in the runner", fn:"runner", note:"The caller has returned; this is the end of the captured example."},
];
export const byPC = new Map(listing.map(instruction => [instruction.pc, instruction]));
export const offsets = [0, -8, -16, -24];

export function movedTraceIndex(index, delta, length) {
  return Math.max(0, Math.min(length - 1, index + delta));
}

export function changedState(before, after) {
  return {
    registers: new Set(["pc","rsp","rbp","rdi","rax"].filter(key => before[key] !== after[key])),
    slots: offsets.map((offset, i) => ({
      wordChanged: before.slots[i] !== after.slots[i],
      activityChanged: (offset >= before.rsp) !== (offset >= after.rsp),
      pointerChanged: (offset === before.rsp) !== (offset === after.rsp),
    })),
  };
}

export function address(offset) {
  return offset === 0 ? "S" : offset < 0 ? "S − " + (-offset) : "S + " + offset;
}

export function word(value) {
  if (value === "unused") return ["—", "Unwritten in the sample"];
  if (value === "runner_return") return ["runner_return", "Return address into the runner"];
  if (value === "caller_resume") return ["caller_resume", "Return address into caller"];
  if (value === "zero") return ["0x0", "Caller’s saved incoming %rbp"];
  if (value === "frame:-8") return ["S − 8", "Callee’s saved copy of caller’s %rbp"];
  throw new Error("Unexpected reference trace word");
}
