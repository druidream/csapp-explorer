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
  contributions. Use the verified GitHub-provided noreply identity for both
  Author and Committer; do not fall back to the personal account email. Never
  claim an unverified model name.
- Default to at most one successful GitHub push per calendar day in Asia/Tokyo.
  Batch local commits. Preserve the last verified push date when resuming. Check
  with the maintainer if the date is uncertain, rather than assuming a new day.
- Before first public release, review all reachable Git history and files for
  personal data, secrets, and unlicensed content. Do not change visibility or
  grant broad credentials without explicit authorization.
- Use GitHub Pages and standard public GitHub-hosted runners only. Do not use
  paid services or run the Pages workflow in a private repository.

- After P1, wait for an owner-approved experiment Intent. Starting at P2,
  follow CMU 15-213 Fall 2015 from Lecture 1. Do not create a page by default.
  Keep Cache Simulator as reference material for possible reuse at Lecture 12.
