# CSAPP Lab

A growing collection of browser-based explorations for computer systems.
Build intuition through small models, not official lab replicas or course
assignment answers.

## Run or test

Python 3.10+ for the local preview and test harness; Node.js 20+ for automated
checks of the browser model. The site needs no dependency install.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
# Open http://127.0.0.1:8000/
python3 -m unittest discover -s tests -v
```

- `site/` is the static web root. `site/lectures/` keeps the Fall 2015 sequence.
- Independent explorations live under `site/explorations/`; the existing Cache
  Experiment Preview remains under `site/labs/`.
- [Integer Representation](site/explorations/integer/) and
  [Floating Point](site/explorations/floating-point/) are interactive
  explorations. The course index cross-links them where relevant.
- `tests/` checks the served site. Add model vectors and behavior tests per lab.
- [Visual foundation](docs/VISUAL_FOUNDATION.md) describes Systems Atlas.
- [Project handoff](docs/MAINTENANCE.md) explains how to resume from a clean clone.
- [Cache reference experiment](docs/CACHE_SIMULATOR.md) is preserved for review at Lecture 12, not selected as the first experiment.

## Deployment

Once the repository is public and GitHub Pages is set to **GitHub Actions**,
pushes to `main` run the tests before deploying `site/`. Bot releases
explicitly dispatch the same workflow after a verified fast-forward. It skips
private repositories and non-main branches and uses standard GitHub-hosted
runners.

## Acknowledgments

Thanks to Carnegie Mellon University's
[15-213: Introduction to Computer Systems](https://www.cs.cmu.edu/~213/) for
inspiring this independent educational project. CSAPP Lab is unofficial and
is not affiliated with or endorsed by Carnegie Mellon University. The site
does not distribute CMU course materials.

## License

Project source is available under the [BSD 3-Clause License](LICENSE). This
license does not apply to external course materials linked from the project.
