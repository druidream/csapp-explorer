# Cache Simulator reference for Lecture 12

**Possible learning question:** Why does swapping two matrix loops change the hit
rate when the same elements are read?

This is a deferred candidate, not a selected implementation or the first
pilot. Revisit it only at Lecture 12, after the owner selects scope.

Use the completed Python experiment as a reference implementation, not as a
browser dependency. The previous project's `cachesim/model.py` separates
address decoding, per-set replacement, and counters from `cachesim/traces.py`.
Keep its deterministic cases as a conformance suite. Port only the calls the
first lab needs to a dependency-free JavaScript module with a UI adapter. Keep
the full Python sweep, report rendering, and raw data outside the initial web
build; no Python service or browser package feed is needed.

## Candidate slice and test contract

- Compare row-major and column-major passes over one 64×64 row-major matrix;
  each element occupies four bytes. Show the next address, set, hit or miss,
  and aggregate counts. Start with a cold 2 KiB direct-mapped data cache, with
  32-byte lines, and expose controls only after the reference cases agree.
- At this geometry, row traversal has 3,584 hits / 512 misses (87.5%) and
  column traversal has 0 hits / 4,096 misses. For the same data, fully
  associative LRU gives 3,584 hits / 512 misses for column traversal.
- Later additions: tiling, associativity, FIFO, seeded Random. Define a
  cross-language PRNG or provide victim-choice fixtures before claiming
  seeded Random parity with Python.
- Make clear this is a modeled, single-level read cache. Hit rate is not a
  timing measurement; this does not model prefetch, hardware latency, TLBs,
  writebacks, or multicore behavior.
