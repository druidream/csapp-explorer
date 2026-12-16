# Maintenance and recovery

The canonical remote, once established, is
`https://github.com/druidream/csapp-lab.git`. Bootstrap work does not prove that
this repository exists or that a given environment can authenticate.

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
