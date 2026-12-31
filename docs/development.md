# Development

Branch and release conventions, how the README images are made, continuous integration.

Part of the [Quincaillerie](../README.md) documentation.

## Development

The project follows **GitHub Flow**:

1. `main` is always releasable and protected: changes reach it only through
   pull requests, nobody pushes to it directly.
2. Every change starts on a short-lived branch from `main`, named after its
   type: `feat/<name>`, `fix/<name>`, `docs/<name>`, `ci/<name>`, …
3. Push the branch and open a pull request into `main`; CI runs on it.
4. Merge when CI is green, then delete the branch.

Releases are made by the nightly release train, not by hand
([releases.md](https://github.com/drscaon/primvaria/blob/main/docs/releases.md) in the
primvaria repository). Every pull request adds its line under *Unreleased* in
`CHANGELOG.md`, under Added, Changed, Removed, Deprecated, Fixed, Security or
Documentation: the headings decide the next version. What breaks a promise of
[1.0](https://github.com/drscaon/primvaria/blob/main/docs/stability.md) goes under
*Changed values* (the drawn or measured values of an existing preset and seed) or
*Removed*, and waits for a new major version, which a person releases. Each night after a
working day (Monday to Friday), `nightly.yml` makes a new minor beta (Added, Changed or
Deprecated entries, at least 7 days after the last minor), raises the last number (only
fixes or documentation, at least 1 day after the last release), makes a beta stable after
7 quiet days, or publishes a development build on the rolling `nightly` GitHub release. It
does nothing when main has no new commit and no beta is due. A release runs the full
checks first, then opens a pull request "Release X.Y.Z" that GitHub merges once its checks
pass; `tag-release.yml` tags it and `release.yml` publishes it, then tells primvaria,
which tests itself with the new version before requiring it.

A versioned `pre-push` hook refuses direct pushes to `main`. Enable it once per
clone with `git config core.hooksPath .githooks` (emergency override:
`ALLOW_MAIN_PUSH=1 git push`).

The README images are made by [`scripts/`](https://github.com/drscaon/quincaillerie/blob/main/scripts/): `readme_images.py` (Blender renders), `physics_gifs.py` (the animations). The logo and the social
preview (`docs/images/social_preview.png`, to upload in the repository's Settings > General >
Social preview) are drawn for the five projects of the suite together.

### Reproducibility references

`tests/test_golden.py` (shared, byte for byte, by the four generators of the
suite) runs each case of `tests/golden/cases.json` through the command line
and compares every pack table it writes (`instances.csv`: the drawn and the
measured values) with the reference stored in `tests/golden/<case>.json`. It
runs on every Python and platform of the CI, so the same version, preset,
seed and options must give the same values on Linux, macOS and Windows.
Numbers agree to a relative 1e-7; text exactly. The generator's version is
the only column left out.

Before a release, every asset the generator can make is also drawn twice and
compared with `tests/golden/every.json`, so that no release changes the values of
one unseen. A new asset goes in the list `every` of `cases.json`.

A failure means the values changed. When the change is wanted, regenerate the
references and say so in the changelog, under *Changed values*:

```bash
PRIMVARIA_GOLDEN_UPDATE=1 pytest tests/test_golden.py
```

### Continuous integration

CI runs at two levels. On every commit (push to `main`, pull request), the fast level: the tests not marked `slow` (`pytest -m "not slow"`), on Linux and Python 3.12 only, and the engine checks on the varied batches only. Before a release, and with **Run workflow** on the Actions page, the full level: every test on Python 3.11 to 3.14 (Linux) and 3.12 and 3.14 (Windows; macOS too before a new major version), the oldest supported version of every package it requires, and the engine checks on the whole catalogue as well. `release.yml` runs the full level first and releases nothing unless it passes. A test is marked `slow` when it takes 8 s or more; run them locally with plain `pytest`.

| Workflow | When | What |
|---|---|---|
| `ci.yml` | every push to `main` and pull request (fast level); before a release and on **Run workflow** (full level) | `ruff check` and `ruff format --check`; `pytest` on Python 3.11 to 3.14 (Linux) and 3.12 and 3.14 (Windows; macOS too before a new major version) at the full level; a command-line smoke test; **the MuJoCo checks of the whole catalogue** and an M8 screwing, then **varied batches** (screws and nuts with crushed threads that must jam, cells and holders with drawn tolerances and springs); **the Blender checks** of the catalogue and of varied batches through the add-on (and, for comparison, by hand); reports kept as run artifacts; build the wheel and sdist, `twine check`, install the wheel in a clean environment. |
| `release.yml` | a pushed tag `v*` (pushed by `tag-release.yml`) | runs `ci.yml` at its full level, checks the tag matches the version in `pyproject.toml`, builds, then creates the GitHub release with the packages and the Blender add-on attached and the notes taken from `CHANGELOG.md`. Versions with `a`, `b` or `rc` are marked as pre-releases. |
| `nightly.yml` | the evenings of Monday to Friday (22:13 in Paris) and on **Run workflow** | the release train's plan; then, for a release, `ci.yml` at its full level and the pull request "Release X.Y.Z"; or a development build on the rolling `nightly` release; nothing without a new commit |
| `tag-release.yml` | a merged release pull request (a push to `main` changing `pyproject.toml`) | tags `vX.Y.Z` with `RELEASE_TOKEN`, which starts `release.yml` |
| Dependabot | monthly | pull requests to update the GitHub Actions and the Python dependencies. |
