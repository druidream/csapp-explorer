# Cache Explorer (Lectures 11 and 12)

The browser plate uses one cold, byte-addressed, read-only cache and an
aligned 4×4 row-major matrix of four-byte elements. It is an original,
simplified teaching experiment, not a measurement of hardware. There are
no writes, prefetching, additional cache levels, or cycle timings.

In the default 32 B cache (16 B blocks, direct mapped), every row fits in
one block. Row-major has 12 hits and 4 misses; column-major has 0 hits and
16 misses. With 64 B capacity and 16 B blocks, either order has 12 hits.
The alternate 0x00/0x20 trace at the default geometry shows two compulsory
misses, then four conflict misses. Switching to two ways lets both blocks
stay in the cache.

A miss is compulsory if the block is new to the trace. Otherwise it is
capacity if it also misses in a fully associative LRU reference of equal
capacity and block size, and conflict if the reference hits. The reference
consumes every access. This operational definition classifies the observed
misses, not the reason for every possible miss on a real machine. See
[Hill and Smith, *Evaluating Associativity in CPU Caches*](https://pages.cs.wisc.edu/~markhill/papers/toc89_cpu_cache_associativity.pdf).

The browser retains every after-access snapshot for deterministic backwards
stepping. The Python test oracle recomputes recency from prior reference
history, independently of the browser's mutable set and shadow structures.
Tests compare line states, every miss label, and aggregate counters.

## Historical offline experiment

The earlier Python Cache Simulator is independent of this browser model.
Its larger 64×64 row-major matrix uses four-byte elements. In a modeled
2 KiB direct-mapped cache with 32-byte lines, row traversal produced 3,584
hits and 512 misses (87.5%); column traversal produced 0 hits and 4,096 misses.
Fully associative LRU at that same capacity produced 3,584 hits in the column
case. That experiment also covered FIFO, seeded Random and tiling. Its
full sweeps, raw data and notes are not website runtime dependencies.
