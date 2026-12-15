# Package checklist

Use this checklist to check a package against the handbook before a release.
Copy the list below into a comment on the package's roadmap issue, tick what is
already true, and open an issue for each item that is not. Link those issues
from the same roadmap issue.

An item is done when someone else can confirm it from the repository, for
example by running a command or opening a file. "Mostly done" is not ticked.

## API

- [ ] Each public object and function has one owner, as in the
      [responsibility table](engineering-style.md#responsibility-boundaries) and
      [renovation-step owners](engineering-style.md#one-owner-for-each-renovation-step).
- [ ] Public names follow the agreed verbs (`check`, `run`, `assess`) and the
      shared names in [terminology and models](terminology-and-models.md).
- [ ] Operations a researcher uses are methods on the objects they hold, and
      the top-level namespace stays small.
- [ ] Results follow the shared results shape: `.table()`, `.plot()`,
      `.export()` and `.to_dataframe()`.
- [ ] Public objects have a short representation that names the object, its
      state and a suggested next step.
- [ ] File and service access sits in the I/O module, as in
      [inputs, outputs and package APIs](io-and-api.md). The package uses other
      packages only through their public APIs.
- [ ] Every renamed or removed public name is listed in the release notes with
      its replacement, as in [renamed public names](engineering-style.md#renamed-public-names).
- [ ] Events use the shared [logging conventions](logging.md).

## Documentation

- [ ] The README follows the [project README template](templates/project-readme.md.tmpl):
      what the package does, how to install it, a short example and links.
- [ ] Text follows the [writing guide](writing-guide.md).
- [ ] Public objects have NumPy-style docstrings with examples that run as
      doctests, as in [docstrings and API docs](docstrings-and-api-docs.md).
- [ ] The Sphinx API reference builds with `-W`.
- [ ] Example notebooks run from a fresh kernel, as in
      [examples and use cases](examples-and-use-cases.md).
- [ ] `RELEASE_NOTES.md` describes changes for users, not for developers.

## Repository basics

- [ ] `LICENSE` is MIT, following the [licensing policy](licensing.md), and
      third-party terms are kept.
- [ ] `CONTRIBUTING.md` points to the handbook's contributor guidance, and the
      README links the [guide for outside researchers](contributing-for-researchers.md).
- [ ] `CITATION.cff` is present and accurate.
- [ ] The GitHub description and topics are accurate.
- [ ] `main` and `dev` exist, `main` is the default branch, and ordinary pull
      requests target `dev`, as in [branches and releases](branches-and-releases.md).
- [ ] The `ci` workflow runs one job per pull request into `dev` or `main`, as in
      [keep CI small](branches-and-releases.md#keep-ci-small).

## Clean-up

- [ ] There are no agent instruction files, handoff notes, session logs or
      chat-style notes. `AGENTS.md`, if present, only points to the contributor
      guidance.
- [ ] Dated evidence snapshots and archive folders are out of `docs/` or removed.
- [ ] Merged and stray branches are pruned, as in
      [prune finished branches](branches-and-releases.md#prune-finished-branches).
- [ ] No branch uses a tool prefix such as `claude/` or `codex/`.

## Packaging

- [ ] The version is written in `pyproject.toml` (or `package.json`) and
      readable without building the package.
- [ ] Dependencies on other EPSM packages are version ranges from PyPI, not Git
      URLs.
- [ ] A clean `pip install` of the built wheel imports and runs the README
      example.
- [ ] A tag-only release workflow publishes to PyPI with trusted publishing, or
      to ghcr.io for applications, as in
      [prepare a release](branches-and-releases.md#prepare-a-release).
- [ ] The package's `dev` head is listed in `epsm`'s `compatibility-candidate.json`.

## Applications

An application, such as EPSM Studio, uses the same checklist with these
changes:

- **API:** check the HTTP API against
  [HTTP APIs in applications](io-and-api.md#http-apis-in-applications). The
  verbs, results shape and representation items apply to any Python package the
  application ships, not to its web pages.
- **Documentation:** a Sphinx reference and doctests are needed only for Python
  code that others import. The HTTP API is documented in the backend README.
  End-to-end browser tests take the place of notebooks.
- **CI:** besides the `ci` job, a pull request may run checks limited by path
  filters to the parts it changes, such as the backend tests when `backend/`
  changes or an image build when a Dockerfile changes.
- **Packaging:** the version is in `package.json` and the backend's
  `pyproject.toml`, and both match. Images are published to ghcr.io from a
  tagged release. The EPSM packages the application runs are pinned in one
  file.

