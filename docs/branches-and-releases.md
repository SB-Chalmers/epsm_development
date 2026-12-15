# Branches and releases

Use the same branch names and working pattern in every EPSM repository. This makes it easier to move between packages and see which version is ready to use.

## The shared branch layout

| Branch | Purpose | Where changes go next |
| --- | --- | --- |
| `main` | The stable release line: reviewed code, working examples and stated limitations | Each published release gets a version tag |
| `dev` | The shared development version, where new work comes together | A tested release goes to `main` |
| `feature/<short-name>` | One feature, fix or documentation change, started from `dev` | A pull request back to `dev` |
| `experiment/<short-name>` | A trial idea or method, started from `dev` | Tested work may go to `dev`; unfinished work stays on the branch |
| `hotfix/<short-name>` | An urgent fix to a released version, started from `main` | A release pull request to `main`, then back into `dev` |
| `release/<version>` | Release fixes while `dev` moves on, started from `dev` | `main`, then back into `dev` |

### Name branches after the work

A branch name tells a reader what the branch changes. Use one of the four
prefixes above, then a few lowercase words joined by hyphens:

- `feature/staged-renovation-packages`
- `feature/fix-atemp-for-attics`
- `experiment/future-weather-morphing`

Do not name a branch after the person or tool that made it. Branches starting
with `claude/`, `codex/` or any other tool name are not used in EPSM
repositories, whoever does the work. Rename such a branch before opening a pull
request (`git branch -m feature/<what-it-does>`).

`dev` is the home of development. Start work from its current version and bring completed changes back there. Keep `dev` usable: code merged into it should pass the development checks. Experiments need their own branch while their behaviour or method is unsettled.

```mermaid
flowchart LR
    D[dev] --> F[Feature or experiment branch]
    F -->|Review and tests| D
    D -->|Release checks| M[main]
    M -->|Version tag| R[Published release]
```

Here, stable means a tested release with a clear scope and known limitations. It does not mean that every building type or scientific method has been validated. A stable handbook can describe a proposed API as long as that status is clear.

## Start a change

First check your branch and local changes with `git status`. Keep any existing work safe. Do not reset, clean away, overwrite or silently stash another person's changes to make the commands fit.

If this checkout contains unfinished work, use a separate worktree from `dev` rather than carrying those edits into another task.

For a repository with a configured remote and an existing `dev` branch:

```sh
git switch dev
git pull --ff-only origin dev
git switch -c feature/read-weather
```

Use `experiment/future-weather` for a trial method. Pick a name that describes one task.

Every change starts with its own issue. Add the issue to the package's roadmap
issue, which rolls up into the platform tracker in `epsm`. Then write the tests, make the change, update the documentation and examples, then open a pull request with **`dev` as its target**. A pull request is a proposed change that others can review before it is merged.

Do not send an ordinary feature or experiment straight to `main`. If an experiment is ready to become a supported feature, state what is supported, add its tests and examples, and merge that work into `dev`. Merging an experiment does not establish scientific accuracy.

## Issues, pull requests and labels

Every change starts with an issue, and every pull request fixes one or more issues.

1. **Open or find an issue.** Search the open issues first. If none fits, open one
   with the bug report or feature request template. Say what is wrong or wanted,
   and what "done" looks like. Small fixes such as typos still get a short issue.
2. **Label it and add it to the roadmap.** Give it a kind label (below), and add it
   to the package's roadmap issue, which rolls up into the platform tracker in `epsm`.
3. **Branch from `dev`** with a descriptive name, as in
   [name branches after the work](#name-branches-after-the-work). Keep the branch to
   the issue's scope; unrelated changes get their own issue.
4. **Open a pull request into `dev`.** Fill in the pull request template and link
   every issue it resolves with a closing keyword, one per line (`Closes #123`).
   Use `Refs #125` for a related issue the pull request does not finish. A pull
   request without a linked issue is not ready for review.
5. **Close the issue by hand.** GitHub closes linked issues only when a pull request
   reaches the default branch, `main`. After a merge into `dev`, close each issue
   with a short comment that names the pull request, and tick it on the roadmap.

If the work turns out larger than the issue, split it into follow-up issues instead
of growing the pull request.

Keep agent instruction files, assistant transcripts and links to them out of the
repository and commit messages. Record decisions in the issue or pull request.

### Shared labels

Every EPSM repository uses the same labels, so one search works across packages.
Each open issue has at least one **kind** label, and an **area** or **status**
label where it fits.

| Group | Label | Use it for |
| --- | --- | --- |
| Kind | `bug` | Something does not work as documented |
| Kind | `enhancement` | New behaviour or a change to existing behaviour |
| Kind | `documentation` | Docs, examples and guides |
| Kind | `decision` | A choice that someone has to make before work can go on |
| Kind | `maintenance` | Repository upkeep: branches, labels, CI |
| Kind | `roadmap` | A package roadmap or the platform tracker |
| Kind | `question` | More information is needed before work can start |
| Area | `api` | Public API and namespace |
| Area | `modelling` | Physics, model behaviour and agreement between engines |
| Area | `data sources` | Datasets, sources and licensing of values |
| Area | `release` | Packaging, tags, PyPI and release preparation |
| Status | `package dependency` | Blocked on another EPSM package |
| Status | `phase-1`, `phase-2` | In this release, or after it |

The GitHub defaults `duplicate`, `invalid`, `wontfix`, `good first issue` and
`help wanted` stay for triage. A repository may add area labels of its own, such as
Studio's `student journey`. Do not use labels named after a tool or assistant.

The list lives in [`labels.json`](labels.json). `scripts/sync_labels.py` creates
missing shared labels in a repository and corrects their colour and description; it
never deletes or renames a label. `--check` changes nothing and also lists open
issues without a kind label:

```sh
python scripts/sync_labels.py SB-Chalmers/epsm_core --check
```

The [GitHub templates](templates/github/) hold the pull request template and the
bug report and feature request templates. Copy them into a repository's `.github/`
folder and adjust the checks list to that repository.

## Prepare a release

EPSM releases all packages together, once, at the end of a development cycle.
This is the **blanket release**. Between releases, finished work stays on `dev`
and nothing is promoted to `main` or tagged. This keeps release work and
Actions minutes to one campaign.

### The rolling candidate

`epsm` keeps two lists of package versions:

- `compatibility.json` names the combination that passed the last release. It
  changes only at a release.
- `compatibility-candidate.json` is the **rolling candidate**: the current `dev`
  commit of each package. Update it as features land in each `dev`, in one pull
  request to `epsm`, so it always shows what the next release will contain.

The full **Release verification** workflow in `epsm` is started by hand. Give it
the full commit SHA of the `epsm` revision whose candidate file you want to
test. Run it once at the freeze, and again only if a fix changes a package.
Do not run it to get another green check on a revision that has already
passed.

### Check all `dev` heads together

Each package's `ci` job installs its siblings from released wheels, so a change
that breaks another package's `dev` branch passes there and shows up only at the
freeze. `epsm` has a check that installs the `dev` head of every package into one
environment and runs each package's own tests against the others.

Run it on your own machine:

```bash
git clone https://github.com/SB-Chalmers/epsm && cd epsm
bash scripts/dev_integration.sh --work ~/epsm-dev-integration
```

It clones or updates every repository in the working directory, installs them
all from those clones, runs each test suite and prints a table of passed,
failed and skipped tests per package. Name packages to run only their suites,
for example `bash scripts/dev_integration.sh epsm_rc epsm_workflows`; every
package is still installed. `--clones DIR` uses clones you already have, as
they are. It needs git, uv, Node.js 22 and a Rust toolchain. Set
`ENERGYPLUS_EXE` to an EnergyPlus 24.2 executable, or the tests that need it
skip themselves. The whole run takes about 35 minutes with EnergyPlus.

The same script runs in the **Dev integration** workflow in `epsm`. It starts
only by hand (Actions, Dev integration, Run workflow): there is no schedule and
no pull request trigger. Run it after a day of merges across packages, and
before Release verification at the freeze. Read a failure in the job summary or
the `dev-integration-logs` artifact, fix it on `dev` in the package that owns
it, and rerun only that package's suite, locally or by naming it in the
workflow's packages field.

### Release steps

1. **Freeze.** Stop merging features. Update the candidate to the frozen `dev`
   heads and run Release verification once. Fix failures on `dev` and rerun
   only the affected checks.
2. **Finish each package.** Set its version in `pyproject.toml` (or
   `package.json`), update `RELEASE_NOTES.md` and any migration notes on `dev`.
3. **Promote.** In each repository, open one release pull request from `dev` to
   `main`. Merge it with a normal merge commit, not a squash or rebase. Go in
   dependency order: Data, then Core, then LCA, RC and smhi2epw, then DB,
   Workflows and Studies, then `epsm`, Viewer, Studio and this handbook.
4. **Tag and publish.** Tag the merged `main` commit as `vX.Y.Z` with the
   package's own version, and create a GitHub release from the tag. The tag
   starts the publishing workflows below. Tags are pushed by a maintainer.
5. **Record the combination.** Copy the released versions into `epsm`'s
   `compatibility.json`, with the platform name for the combination (for
   example `EPSM 2026.12`), and record the release in this handbook.
6. **Sync.** Merge `main` back into `dev` in every repository, so both branches
   point at the same history.

Research studies pin those versions or exact commits; they do not follow a
moving branch name. Never move or reuse a published release tag. A correction
needs a new version.

If development must continue while a release is being checked, start a
temporary `release/X.Y.Z` branch from the frozen `dev` commit. Put only release
fixes there, then merge it into `main` and back into `dev`.

### Publish Python packages to PyPI

Each Python package has a `release.yml` workflow that runs on a `v*` tag only:

1. Check that the tag matches the version in `pyproject.toml`.
2. Build the sdist and wheel once with `python -m build` (or `maturin` for
   `epsm_rc`, which builds a wheel per platform).
3. Install the built wheel in a clean environment and import it.
4. Upload with [`pypa/gh-action-pypi-publish`](https://github.com/pypa/gh-action-pypi-publish)
   using [trusted publishing](https://docs.pypi.org/trusted-publishers/). The
   job runs in a `pypi` environment with `id-token: write`; no API token is
   stored in the repository.
5. Attach the same files to the GitHub release.

Set up the trusted publisher on PyPI once per package (project, repository,
workflow file and environment name). A package's dependencies on other EPSM
packages use version ranges from PyPI, not Git URLs, so `pip install epsm`
works without access to the source repositories.

### Publish container images to ghcr.io

Applications that run on a server, such as Studio, publish images to the GitHub
Container Registry (`ghcr.io/sb-chalmers/<image>`) on a `v*` tag only:

1. Log in with [`docker/login-action`](https://github.com/docker/login-action)
   and the workflow's `GITHUB_TOKEN`, with `packages: write` permission.
2. Make tags with [`docker/metadata-action`](https://github.com/docker/metadata-action):
   the version (`0.4.0`), the minor version (`0.4`) and the commit SHA.
3. Build and push once with [`docker/build-push-action`](https://github.com/docker/build-push-action).

Deploy a server by pulling a version tag, never `latest`, so a deployment
names the exact release it runs. Pull requests may build an image to check
the `Dockerfile`, but do not push it.

## Fix an urgent problem in a released version

For a small urgent release fix, start `hotfix/<short-name>` from `main`. Keep the fix narrow, test it and use a reviewed release pull request to merge it into `main`. Tag the new patch release, then merge `main` back into `dev`.

This is the exception to starting ordinary work from `dev`. It lets a released version receive a fix without taking unfinished features from development.

## Set up a new repository

Start `main` with a checked baseline. Create `dev` from it once:

```sh
git switch main
git switch -c dev
```

If the repository has a remote, publish both branches and set `dev` to track its remote counterpart:

```sh
git push -u origin main
git push -u origin dev
```

Keep both branches. Use `main` as the repository's default branch and direct development pull requests to `dev`. The [branch-policy template](templates/branch-policy.md.tmpl) can be copied into each repository's contribution guide or README.

## Protect the shared branches

Where the repository host supports protection, protect `main` and `dev` with
pull requests and the agreed checks. Block force pushes and deletion. Allow
normal merge commits so the release path described above remains possible.

Run development checks once per pull-request revision, for pull requests into
`dev` or `main`. Do not also run the same suite on feature-branch pushes, label
changes, or the merge push. Use one stable check name, `ci`, and cancel obsolete
runs for the same pull request. A routine branch synchronization is not a release.

Do not require every feature branch to be updated after every unrelated `dev`
merge. Resolve actual conflicts and rerun checks when the proposed code changes.
Where protection is available, require the `ci` result and a pull request; request
another maintainer's review when one is available. Do not add a merge queue or
additional approval layers without a demonstrated need.

These are settings to apply when each repository adopts the policy. Adding this page does not configure branch protection or change other repositories.

## Keep CI small

| Check | When it runs | Scope |
| --- | --- | --- |
| `ci` | Pull requests into `dev` or `main` | One Python 3.13 job, or Node.js 22 for frontend work; package tests and a build |
| Dev integration | By hand in `epsm`, after merges across packages and at the freeze | Every package's `dev` head installed together; each package's own tests |
| Release verification | Explicitly before a version tag or publication, or when an affected integration needs it | Supported Python versions, installed packages, real engines, database or browser checks and examples |
| Platform metadata report | Weekly or explicitly requested in `epsm` | Dependency metadata and source references; no downstream workflow dispatches |

Each package states its exact development commands in `.github/workflows/ci.yml`
and their scope in `docs/ci.md`. Packages call the shared
[reusable workflows](ci.md#shared-workflows) instead of copying their steps. Development checks must work without a live
provider, production database or engine download. Core may use the supported
Data package; other packages install only the collaborators their selected tests
need. Tests needing omitted optional integrations remain release checks, and a
development pass must not be described as full ecosystem or scientific validation.

Run affected integration tests before merging changes to physics, database
behaviour, browser interaction or package boundaries. Keep those tests available
in the explicit release workflow instead of reinstalling the full ecosystem for
every documentation edit. A missing required release prerequisite is a failure,
not a passing skipped check.

Use the same immutable dependency selection for a release's verification and
publication. An optional manual candidate-manifest input may select a different
cohort; PR labels and mutable repository variables must not select it. Keep the
source identities and resulting receipts together. Do not dispatch extra runs
solely to produce more green checks on an already checked revision. Manual
dispatch checks do not replace a PR's required `ci` result.

Read a failure before retrying it. Dependency conflicts, unavailable credentials
and account spending restrictions need a configuration change, not repeated full
runs. After fixing the cause, rerun only the failed jobs when possible. Preserve
the original failure history.

## Prune finished branches

After a normal merge into `dev`, delete the completed feature branch
locally and remotely once its tip is an ancestor of `dev`. Keep explicitly named
ongoing experiments. For an earlier squash merge, review or merge the remaining
history before deleting it; do not assume a closed PR proves all commits survived.
Never discard dirty worktrees as part of pruning. Keep their files and commit
identity recoverable before releasing a checked-out branch name.

Promote the checked `dev` history to `main` with a normal merge when requested,
then bring the resulting `main` history back into `dev`. Both branches should
point to the same commit after a completed synchronization. This maintenance
does not itself create a version tag, publish artifacts or deploy an application.
When `main` is already an ancestor of a checked development merge, it can be
fast-forwarded to that same commit for an explicitly requested synchronization.
Retain the development PR and check receipt; a second release campaign is only
needed when publishing a new version.

For the underlying Git commands, see [Git's branching guide](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows). For hosted protection settings, see [GitHub's protected-branch guide](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
