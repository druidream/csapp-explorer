# CSAPP Lab

A growing collection of browser-based experiments for computer systems. The first
candidate is a Cache Simulator; this commit is a previewable project baseline,
not an implementation of the browser simulator.

## Run or test

Python 3.10+; no dependency install.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
# Open http://127.0.0.1:8000/
python3 -m unittest discover -s tests -v
```

- `site/` is the static web root. Each experiment owns a folder under `site/labs/`.
- `tests/` checks the served site. Add model vectors and behavior tests per lab.
- [Project handoff](docs/MAINTENANCE.md) explains how to resume from a clean clone.
- [Cache candidate](docs/CACHE_SIMULATOR.md) records scope and reuse decisions.

No hosted service, paid dependencies, or GitHub Actions are needed for this
baseline. No public deployment or license grant is implied by this prototype.
