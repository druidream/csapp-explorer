# Repository instructions

- GitHub `druidream/csapp-lab` is the canonical remote once verified. Treat local
  checkouts as disposable; do not read or modify any other repository.
- Start with README and docs/MAINTENANCE.md. Check status and sync with
  `git pull --ff-only` when clean. Never discard uncommitted work or force-push.
- Each lab needs a learning question, a runnable experiment, labeled assumptions,
  and automated coverage of its reference cases. Keep unrelated changes out.
- Run `python3 -m unittest discover -s tests -v` before handing off. Report the
  tests actually run, the commit SHA, remote state, and any verification gaps.
- Use English commit messages and a truthful Co-authored-by trailer for AI
  contributions. Never impersonate the owner or claim an unverified model name.
- Default to at most one successful GitHub push per calendar day in Asia/Tokyo.
  Batch local commits. Preserve the last verified push date when resuming. Check
  with the maintainer if the date is uncertain, rather than assuming a new day.
- Keep the repository private. Do not deploy publicly, grant broad credentials,
  use billable services or enable hosted CI without explicit authorization.
