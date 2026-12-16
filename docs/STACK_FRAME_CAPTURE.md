# Stack Frame reference capture

The published diagram replays `site/explorations/stack-frame/trace.json`. It is a
fixed example, not an assembly interpreter. The teaching sequence is an original
System V AMD64 caller and a one-argument `add_one` function in
`tests/native/stack_sequence.S`.

On Linux x86-64, a small C harness (`tests/native/capture_stack.c`) records
the CPU register context and four words of a dedicated test stack. The harness
uses hardware single-step traps and a separate signal stack so recording
does not write into the sample stack. The trace stops at the instruction
after the runner's call. The runner starts the caller at an aligned call site
with known registers, and the caller returns 42.

The fixture keeps relative stack addresses so that process layout is irrelevant.
`S` is the measured stack pointer on caller entry, `null` encodes an original
zero frame pointer, and symbolic stack words resolve against the actual
assembled labels. “Unwritten” means the word still has this harness's initial
placeholder bytes. A returned slot's bytes are still captured even after it
becomes inactive. The stack pointer moves toward lower addresses when pushing;
the shown frame-pointer prologues are choices in this example, not ABI mandates.

Run the full tests with:

```sh
python3 -m unittest discover -s tests -v
```

The test suite compares all 12 published snapshots with fresh hardware
execution on Linux x86-64 and checks the actual machine-code call target,
the following instruction address, and the return opcodes with `objdump`.
On other architectures, the independent hardware capture is skipped;
fixture invariants and browser-model checks still run.
