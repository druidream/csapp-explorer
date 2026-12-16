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
4. Run the README test command and launch the preview. Change only the agreed lab.
5. Record the actual test result locally. After an authorized daily push, verify
   the remote ref, and record its SHA and Japan-local push date in the Activity.
   A local-only commit is not a remote source of truth. If it cannot be pushed
   yet, preserve a private Git bundle checkpoint and say so.

## Add a lab

Create `site/labs/<slug>/`, link it from the home page, and add deterministic test
cases. Start with one question that a learner can answer by changing an input.
State which real-world behavior is omitted. Use original text, assets, and
examples; link to course materials rather than republishing them.

## Course sequence and experiment approval

- P1 ends after a verified Pages deployment. Pause and wait for the owner's
  first experiment Intent. Do not implement an experiment as part of P1.
- Starting at P2, follow the official
  [CMU 15-213 Fall 2015 schedule](https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/schedule.html)
  from Lecture 1, in lecture order. A lecture may have no experiment or may
  reuse an existing one; it need not get its own page.
- During review, the owner chooses whether an experiment is needed and approves
  its scope and acceptance criteria. Wait for that Intent before building.
- Preserve the earlier Python Cache Simulator and its results as reference
  material. Re-evaluate reuse at Lecture 12 only; it is not the first pilot.

## Commit identity

For every new project commit, use the official GitHub noreply address shown
for `druidream` in GitHub's email settings for both Author and Committer.
Use repository-local Git settings and verify the remote commit identity and
account attribution. Keep the real AI Co-authored-by trailer whenever
applicable. Do not use a Connector write that cannot be verified to honor
this identity. If it cannot, prepare and validate the changes in the cloud
and use an already authenticated Git transport with the correct identity.
