# Maintenance and recovery

The canonical remote is `https://github.com/druidream/csapp-explorer.git`; GitHub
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
C compiler and GNU binutils (already on the CI runner). The static website needs no packages or Vite build. Pages publishes `site/`
unchanged; use relative asset and navigation URLs under the project prefix.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
# Open http://127.0.0.1:8000/
python3 -m unittest discover -s tests -v
```

## Repository layout

- `site/`: published static files; `site/lectures/` holds the Fall 2015 course index.
- `site/explorations/`: interactive Explorations, including Cache. The old
  Cache preview URL under `site/labs/` redirects to the Cache Explorer.
- `tests/`: product served-site checks, model tests, and the related-lecture generator.
- [Design Language research archive](design-language/RESEARCH_ARCHIVE.md): independent evidence and research tests; not a release dependency.
- `docs/`: maintenance notes, [Systems Atlas visual foundation](VISUAL_FOUNDATION.md),
  and the [Cache reference notes](CACHE_SIMULATOR.md).

## Deploy the website

The public repository publishes only `site/` via the
`Test and deploy GitHub Pages` workflow. A normal push to `main` triggers its
tests. A manual dispatch may leave `expected_sha` blank, or set it to the
exact commit to deploy; any other value skips both the test job and the
deploy job. An Actions Bot
release dispatches that workflow only for the SHA it just promoted. Before
deploying, the workflow rereads `main` and continues only when that tip
equals `GITHUB_SHA`. Pages deploys only after the tests pass and only from
public `main`, using standard GitHub-hosted runners.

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

### Relay v3

Normal production releases use the owner-authenticated Dot publish v3
transport. Install `.github/workflows/dot-ref-ingress.yml`,
`.github/workflows/dot-publish.yml` (still named `Dot release relay`), and
`.github/scripts/dot_publish.py` together on `main`. Both entry points load
that script from the immutable default-branch revision. The owner creates
`dot-publish-v3/<manifest-blob-sha>` at the current main SHA. Ingress is
read-only. The publisher runs from `main` and binds the upstream identity,
attempt, repository, workflow path, ref, and baseline.

The release allowlist is unchanged: root files `AGENTS.md` and `README.md`,
plus `docs/`, `site/`, and `tests/`. Hosting controls (`site/CNAME`,
`site/.nojekyll`) and the whole `.github/` tree stay protected. A later
protocol change is a reviewed owner bootstrap, not a relay self-update.
`dry-run` accepts only a new `docs/dot-publish-v3-fixture.txt` whose bytes
are `Public Dot publish v3 fixture.` plus one LF. Do not commit that fixture
to `main`.

Keep the subject to 72 characters, and the body to 720 characters, at most
10 lines of 88 characters each. Use permitted printable ASCII punctuation.
Do not include metadata trailers, email addresses, secrets, or private
information in a public manifest. The manifest blob is at most 2,048 bytes.
Probe and Publish use the same subject and body. The relay adds the protocol
trailers and `Co-authored-by: OpenAI Dot <noreply@openai.com>`, then compares
the full message, tree, parent, and bot identity. A mismatch fails closed.
Probe does not create a candidate commit. The printed SHA is a prediction,
not a resolvable commit link. If a Probe expires, rerun it against the
current main and use the newly reported SHA for approval: the Probe run ID
and timestamp are part of the predicted commit.

Publish recomputes that Git SHA,
creates it as `github-actions[bot]`, and fast-forwards `main` with
`force: false`.

Switch this installation as one ordinary non-forced commit,
`ci: migrate CSAPP Lab publish to v3 [skip ci]`, only after the owner
authorizes it and only when no v2 release request is in flight. Do not
deploy the site as part of that commit, and do not dispatch Pages by hand
for the workflow change. The first Publish after the switch stays unrun
until the owner approves one specific candidate.

#### Acceptance

Dot accepts the installed protocol only when all of the following hold:

- `Dot ref ingress`, `Dot release relay`, and `Test and deploy GitHub Pages`
  are registered on those exact workflow paths.
- A real Connector dry-run passes, and a dry-run outside the fixture is
  rejected.
- A probe completes without a production commit. Dot recomputes the printed
  candidate SHA independently.
- `main`, Pages, Issues, and pull requests are unchanged, and the transport
  ref has been deleted.

#### Recovery

Stop on an unexpected result and keep the run evidence. Do not automatically
retry a write, force-push, roll `main` back, or restore the retired Issue
publisher. If `main` has advanced but Pages looks wrong, first record the
actual `main` SHA, the Pages run, and the deployed revision. Any recovery
action needs a separate owner authorization. If nothing was deployed and
`main` is still the candidate, retry only the existing Pages manual dispatch
with that `expected_sha`. Do not promote again to recover a deployment.

## Native example verification

[Stack Frame capture notes](STACK_FRAME_CAPTURE.md) explain how CI records and
checks the original x86-64 example. No compiler or debugger runs in the browser.

## Website language and existing reference pages

The English edition is canonical at
`https://druidream.github.io/csapp-explorer/`. The paired Japanese edition
lives under `/csapp-explorer/ja/`. The former `/csapp-lab/` Pages path is
not a redirect; update saved links to the new prefix. Edit English HTML, then update `docs/ja-static.tsv` for plain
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
separate release approval. The first Publish after the v3 installation is
the exception: it waits for the owner to approve one specific candidate.
The owner still decides experiment Intent and scope.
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
