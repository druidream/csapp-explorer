# Repository instructions

- GitHub `druidream/csapp-explorer` is the sole source of truth. Treat local
  checkouts as disposable; do not read or modify any other repository.
- Start with README and docs/MAINTENANCE.md. Check status and sync with
  `git pull --ff-only` when clean. Never discard uncommitted work or force-push.
- Each lab needs a learning question, a runnable experiment, labeled assumptions,
  and automated coverage of its reference cases. Keep unrelated changes out.
- Run `python3 -m unittest discover -s tests -v` before handing off. Report the
  tests actually run, the commit SHA, remote state, and any verification gaps.
- Use English commit messages and a truthful Co-authored-by trailer for AI
  contributions. Prefer a verified GitHub App or bot for Author and Committer.
  Do not impersonate the owner, expose a personal email, or claim an
  unverified model name.
- Release complete, tested, independently verifiable milestones. Group related
  changes; avoid fragmented commits and redundant deployments. There is no
  daily release cap. Publish verified milestones when ready without a scheduled
  time or a separate release approval. This does not replace Intent approval
  or authorize new scope.
- Before first public release, review all reachable Git history and files for
  personal data, secrets, and unlicensed content. Do not change visibility or
  grant broad credentials without explicit authorization.
- Use GitHub Pages and standard public GitHub-hosted runners only. Do not use
  paid services or run the Pages workflow in a private repository.

- After P1, wait for an owner-approved experiment Intent. Starting at P2,
  follow CMU 15-213 Fall 2015 from Lecture 1. Do not create a page by default.
  Keep Cache Simulator as reference material for possible reuse at Lecture 12.

- English is the default edition at the existing URLs; Japanese mirrors it
  under `site/ja/`. Keep lesson text, controls, status, errors, and accessible
  labels complete in both editions. Do not translate code or mathematical
  notation. Use the shared model and the existing localization generator.
- The Cache Explorer replaces the former Experiment Preview. Keep its original
  Python experiment in the maintenance reference, not as a website dependency.

- The owner defines Intents, makes product decisions, and accepts outcomes.
  Dot implements, tests, submits and deploys, preferably via the GitHub
  Connector. Use a direct update or a PR as appropriate. Do not make downloads,
  archive extraction, or manual Git pushes a routine requirement for the owner.
  Preserve tested content, not the SHA of a local staging commit.
