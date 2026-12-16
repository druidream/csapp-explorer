# Maintenance and recovery

The canonical remote is `https://github.com/druidream/csapp-lab.git`; GitHub
`main` is the sole source of truth. Local bundles are recovery or staging artifacts.
Fetching via the connector is not the same as an authenticated Git CLI session.

## Clean checkout

1. Clone the exact remote or inspect the configured origin of an existing clone;
   never substitute a similarly named project or a scratch verification remote.
2. Check `git status --short --branch`, then fast-forward only from the remote.
   Stop on divergence or someone else's changes.
3. Read README, AGENTS.md, this page, the target lab notes, and recent commits.
4. Run the [local test command](#run-and-test) and launch the preview. Change only the agreed scope.
5. Record the actual test result locally. After publishing a tested milestone, verify
   the remote ref, and record its SHA and Japan-local push date in the Activity.
   A local-only commit is not a remote source of truth. If it cannot be pushed
   yet, preserve a private Git bundle checkpoint and say so.

## Run and test

Python 3.10+ runs the preview server and test harness. Node.js 20+ runs the
browser model tests. The Linux x86-64 native trace check additionally uses a
C compiler and GNU binutils (already on the CI runner). The website itself
needs no packages.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
# Open http://127.0.0.1:8000/
python3 -m unittest discover -s tests -v
```

## Repository layout

- `site/`: published static files; `site/lectures/` holds the Fall 2015 course index.
- `site/explorations/`: interactive Explorations, including Cache. The old
  Cache preview URL under `site/labs/` redirects to the Cache Explorer.
- `tests/`: served-site checks, model tests, and the related-lecture generator.
- `docs/`: maintenance notes, [Systems Atlas visual foundation](VISUAL_FOUNDATION.md),
  and the [Cache reference notes](CACHE_SIMULATOR.md).

## Deploy the website

The public repository publishes only `site/` via the
`Test and deploy GitHub Pages` workflow. A normal push to `main` triggers its
tests; an Actions Bot release explicitly dispatches it after a verified
fast-forward. Pages deploys only after the tests pass and only from public
`main`, using standard GitHub-hosted runners.

## Add a lab

Create a standalone Exploration under `site/explorations/<slug>/`, link it
from the home page, and add deterministic test cases. Start with one question
that a learner can answer by changing an input.
State which real-world behavior is omitted. Use original text, assets, and
examples; link to course materials rather than republishing them.

## Related lectures

Edit `docs/explorations.json` and run `python3 tests/course_links.py --write`
when changing the links. This one catalog supports several lectures per
exploration and several explorations per lecture; an empty list is valid.
The generated links appear in homepage rows, detail headers, and the lecture
index. They are ordinary HTML and work without
JavaScript. CI checks them against the catalog; the published site has no
database, metadata fetch, or build-time dependency beyond the existing tests.

## Course sequence and experiment approval

- P1 established the verified Pages release workflow. P2A establishes
  [Systems Atlas](VISUAL_FOUNDATION.md) without implementing a new experiment.
  After Visual Foundation is accepted, P2B waits for the owner's explicit
  first experiment Intent.
- Starting at P2, follow the official
  [CMU 15-213 Fall 2015 schedule](https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/schedule.html)
  as a course reference. Explorations do not need to map one-to-one to
  lectures. Keep the existing Lecture Navigation unless a navigation redesign
  is explicitly scoped. Do not reproduce official lab assignments or answers.
- During review, the owner chooses whether an experiment is needed and approves
  its scope and acceptance criteria. Wait for that Intent before building.
- Preserve the earlier Python Cache Simulator and its results as reference
  material. The browser Cache Explorer uses a smaller, independent model.

## AI-led release and commit identity

GitHub main is the sole source of truth. The owner sets Intent, makes product
decisions, and reviews the results. Dot writes and tests changes, then owns
submission and deployment. Prefer the GitHub Connector; use a direct
fast-forward or a pull request according to the risks and repository rules.
The tested file tree matters, not a locally generated commit SHA. Do not make
the owner download, unpack, or push release bundles.

Use a verified GitHub App or bot identity for Author and Committer when
available and record real AI contributions in a Co-authored-by trailer.
There is no requirement to attribute the commit to the owner or to use the
owner's noreply address. Never impersonate the owner or use a transport that
publishes a personal email. When testing a new write path, verify identity
before updating main. Recheck the deployed commit, test run and live website
after release. If identity cannot be kept private, stage validated changes
and report the authorization blocker rather than publishing them anyway.

### Relay v2

Normal production releases use the owner-authenticated `Dot release request v2`
issue protocol. Dot prepares the exact tested tree and supplies an English
Conventional Commit via `message.subject` and optional `message.body`. Keep the
subject to 72 characters, and the body to 720 characters, at most 10 lines of
88 characters each. Use permitted printable ASCII punctuation; do not include
metadata trailers, email addresses, secrets, or private information in a
public release request. The complete JSON payload is limited to 1,500 bytes.

Send the identical message object in Probe and Publish. The relay appends the
fixed AI co-author trailer and compares the full commit message, tree, parent,
and bot identity before promotion. A mismatch fails closed. The allowlist
continues to prohibit changes to workflows: a future protocol upgrade needs a
separately reviewed owner bootstrap, not a relay self-update.

## Native example verification

[Stack Frame capture notes](STACK_FRAME_CAPTURE.md) explain how CI records and
checks the original x86-64 example. No compiler or debugger runs in the browser.

## Website language and existing reference pages

The English site at the original URLs is canonical. The paired Japanese edition
lives under `/ja/`. Edit English HTML, then update `docs/ja-static.tsv` for plain
text/accessible attributes and `docs/ja-rich.tsv` for intact inline code.
Run `python3 tests/course_links.py --write` followed by
`python3 tests/localize.py --write` and commit both editions. CI checks the
result is reproducible and language links are reciprocal. The generator
produces static HTML, so reading and switching editions need no JavaScript.

Interactive pages use the same controllers, models and trace files. Choose
dynamic prose with `T(en, ja)` in controllers, leaving identifiers,
instructions, flags, values and labels used as data intact. Review Japanese
wrap, focus visibility, error states and SVG text in the browser. The link
switch loads the paired page rather than carrying over a running experiment.

The Cache Explorer belongs to Lectures 11 and 12. Its published assumptions
and reference cases are separate from the historical Python experiment. No
lecture requires a dedicated page.

## Release cadence

Publish a coherent milestone once it is complete, tested, and independently
verifiable. Batch related changes and skip redundant deploys, but there is no
daily limit or required release window. Dot may publish authorized work through
the verified GitHub Actions Bot as soon as it is ready, without obtaining a
separate release approval. The owner still decides experiment Intent and scope.
Verify the deployed commit, CI, and live Pages output before reporting success.

### Numeric figures and C layout

Floating Point plots exact binary16 coordinates as integer ticks of 2⁻²⁴.
The local line zooms linearly to the selected finite neighbors; a separate
fixed logarithmic scale compares absolute finite gaps. Python's independent
binary16 decoder checks coordinates and gaps for all 65,536 patterns.

Memory Layout models ordinary C scalar members on System V AMD64. On Linux
x86-64, the test suite generates and compiles C11 declarations for all 30
selectable field orders, and compares the browser model against native
`sizeof`, `_Alignof`, `offsetof`, and the actual distance between two array
elements. Native verification uses the same system C compiler already needed
by the Stack Frame test.

### Floating viewport and control-flow captures

The floating-point viewport maintains its own center and span in exact
binary16 ticks of 2⁻²⁴. Selecting or stepping changes only the highlighted
value. Pan, zoom and explicit jump/centering controls change the viewport.
The jump presets at 1, 2 and 1024 use the same width; the first-normal
preset zooms in on the subnormal seam. Very dense views merge visually
coincident marks, while the position count still covers every distinct
finite value. Python checks complete visible sets and positions for
hundreds of viewports, including the full finite range.

Control Flow replays bounded native x86-64 instruction traces, not an
instruction interpreter. Its checked-in C reference and equivalent original
assembly are compiled separately in the same executable; the capture harness
compares their returned values. Linux single-step snapshots record the CPU
registers, flags and instruction addresses, and tests independently compare
all of them against the arithmetic reference and the disassembled listing.
To refresh the trace on Linux x86-64, run
`python3 tests/control_capture.py --write`, then run the full suite.
