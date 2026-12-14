# Continuous integration

Pull requests into `dev` or `main` run one `ci` job on Python 3.13
(Node.js 22 for JavaScript). The development job checks this package and its
necessary dependencies; it does not certify the entire EPSM ecosystem.
The executable commands are in [.github/workflows/ci.yml](../.github/workflows/ci.yml).

Run **Release verification** explicitly before tagging or publishing a release,
and when a change needs the full engine, database, browser or installed-package
checks. Select one exact dependency cohort and keep that selection through the
release; do not use labels to change the tested dependencies. A merge or branch
synchronization does not publish a release or dispatch another full suite.

Do not retry dependency conflicts or missing credentials unchanged. Fix their
cause, then rerun only the affected checks. Preserve failing evidence.

## Shared workflows

The shared CI steps are kept once, in this repository, as
[reusable workflows](https://docs.github.com/en/actions/sharing-automations/reusing-workflows).
A package's `ci.yml` keeps its own triggers and concurrency and calls the shared
job:

```yaml
name: Development checks
'on':
  pull_request:
    branches: [dev, main]
  workflow_dispatch: null
permissions:
  contents: read
concurrency:
  group: ci-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
jobs:
  ci:
    uses: SB-Chalmers/epsm_development/.github/workflows/python-checks.yml@main
    with:
      install: python -m pip install -e ".[dev]"
      test: python -m pytest -q
```

[`python-checks.yml`](../.github/workflows/python-checks.yml) runs one job on
Ubuntu 24.04. Its inputs are:

| Input | Default | Use |
| --- | --- | --- |
| `python-version` | `3.13` | The Python version for the job |
| `prepare` | empty | Commands run before installing, such as downloading sibling wheels; `GH_TOKEN` holds the caller's token |
| `install` | `python -m pip install -e ".[dev]"` | Install the package and its test tools; empty skips the step |
| `test` | `python -m pytest -q` | The offline development checks; several lines are allowed |
| `build-wheel` | `true` | Build the wheel after the tests |
| `timeout-minutes` | `15` | The job's time limit |

The check then appears as `ci / checks`. Use that name if branch protection
requires a check.

Call the workflow at `@main`, so packages pick up shared changes only when the
handbook is released. Until the December 2026 release puts the file on `main`,
use `@dev`. This repository calls its own copy with
`uses: ./.github/workflows/python-checks.yml`.

### Artefact check

[`artefact-check.yml`](../.github/workflows/artefact-check.yml) runs
[`scripts/check_artefacts.py`](../scripts/check_artefacts.py) on every tracked
file. It fails when it finds files for coding tools (`CLAUDE.md`, `.cursor/`,
`.github/copilot-instructions.md` and similar), handoff notes, session logs,
branch names with tool prefixes, or an `AGENTS.md` that does more than point to
`CONTRIBUTING.md`. Every EPSM repository runs it as a second job in `ci.yml`:

```yaml
jobs:
  artefacts:
    uses: SB-Chalmers/epsm_development/.github/workflows/artefact-check.yml@main
```

Until the December 2026 release, use `@dev` and add
`with: {handbook-ref: dev}`. Run it locally from a repository root with
`python path/to/epsm_development/scripts/check_artefacts.py`.

A file that must mention the wording, such as a guide that explains this rule,
can be listed in `.github/artefact-check-ignore`, one glob pattern per line.
Keep that list short and add a comment for each entry.

Change a shared workflow only through a pull request here, and keep its inputs
backwards compatible. A new input needs a default that keeps the current
behaviour.

See the [shared branch and CI policy](https://github.com/SB-Chalmers/epsm_development/blob/main/docs/branches-and-releases.md).
