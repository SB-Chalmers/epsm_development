# Contributing as an outside researcher

EPSM is built at Chalmers, but it is meant to be used and improved by others.
This page is for researchers outside the core team who want to report a
problem, correct a value or add a feature. You do not need to know the whole
platform to help.

## Ways to help

You can help without writing code:

- **Report a wrong or missing value.** Give the value, the value you expect
  and a source we can check, such as a publication with its page or table.
- **Report a bug.** Give the package version (`python -m pip show <package>`),
  a short example that shows the problem and the full error message.
- **Describe a use case.** Tell us what you want to do with EPSM and where it
  falls short. Real use cases decide what we build next.
- **Improve the documentation.** A clearer sentence or a working example helps
  the next person.

Code contributions are welcome too. Start with an issue, so we can agree on
the change before you spend time on it.

## Find the right package

Each package owns one part of the work. Open the issue in the package that
owns the thing you want to change. If you are not sure, open it in
[`epsm`](https://github.com/SB-Chalmers/epsm/issues) and we will move it.

| If your question is about | Open it in |
| --- | --- |
| Using EPSM from Python, comparing renovation packages, results tables | `epsm` |
| Archetypes, constructions, materials, renovation measures, prices or climate factors | `epsm_data` |
| Building geometry, EnergyPlus models and simulation results | `epsm_core` |
| The fast reduced-order (RC) thermal model | `epsm_rc` |
| Life cycle assessment (LCA) and life cycle cost (LCC) | `epsm_lca` |
| Swedish building records and evidence | `epsm_db` |
| Weather files from SMHI data | `smhi2epw` |
| Running many buildings or parameter studies | `epsm_workflows` |
| Study archives and summaries | `epsm_studies` |
| The web application | `epsm_studio` |
| The 3D viewer | `epsm_viewer` |
| How we write code and documentation | `epsm_development` (this handbook) |

The [responsibility table](engineering-style.md#responsibility-boundaries)
gives the full list of what each package does and does not do.

## Propose a change

1. **Open an issue** describing the change: what is wrong or missing, what you
   expect, and how you will check it.
2. **Fork the repository** on GitHub and create a branch from `dev`, named
   after the change, such as `feature/add-district-heating-factors`. `main`
   holds releases only.
3. **Install the package for development.** Each package's `CONTRIBUTING.md`
   gives the exact commands. The EPSM packages are not on PyPI yet, so the
   command also installs the sibling packages from their `dev` branches, for
   example in `epsm_lca`:

   ```sh
   python -m pip install -e ".[dev]" \
     "smhi2epw @ git+https://github.com/SB-Chalmers/smhi2epw.git@dev" \
     "epsm_data @ git+https://github.com/SB-Chalmers/epsm_data.git@dev" \
     "epsm_core @ git+https://github.com/SB-Chalmers/epsm_core.git@dev"
   python -m pytest -q
   ```

   Packages that depend on `epsm_rc` build its Rust kernels, which needs a
   [Rust toolchain](https://rustup.rs).

4. **Make the change with a test.** Write a test that shows the behaviour you
   want, then the change that makes it pass. Update the docstring and any
   example that uses it. See [How to contribute](../CONTRIBUTING.md) for the
   test-first steps and the [writing guide](writing-guide.md) for style.
5. **Open a pull request into `dev`.** Say what changed, how you checked it and
   anything you are unsure of. Link the issue.

A maintainer reviews the pull request. Small, focused changes are reviewed
fastest. The [branch and release guide](branches-and-releases.md) explains what
happens after a merge.

## Changes to scientific values or methods

EPSM is used for research, so a change to a value or method needs evidence:

- Give a source for every new or changed value: a publication with page or
  table, a standard, a product declaration or a short note explaining the
  choice. Keep units with every number.
- Explain how the change affects results, with a before-and-after comparison
  for a small example.
- Do not fit physical inputs, such as U-values, to measured energy use to make
  results agree.
- A new method that is not yet validated goes on an `experiment/` branch and is
  labelled as such in its documentation.

## Licensing and data

EPSM's own code and documentation use the MIT license. By contributing, you
agree that your contribution is shared under it. See the
[licensing policy](licensing.md).

Only contribute data you have the right to share openly. Do not add values
from licensed or paid datasets (for example commercial cost databases or
purchased product declarations) unless their terms allow public
redistribution. If you are unsure, ask in the issue first.

## Credit

Contributors are named in the release notes of the release that includes their
work. If your contribution is substantial, such as a new method or dataset, we
will discuss how to credit it in the package's `CITATION.cff` and in related
publications.

## Questions

Open an issue in the package that seems closest, or in
[`epsm`](https://github.com/SB-Chalmers/epsm/issues). Questions are welcome:
if something was hard to find, the documentation needs fixing.
