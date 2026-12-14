# prnotes

[![Actions Status][actions-badge]][actions-link]
[![Documentation Status][rtd-badge]][rtd-link]

<!--
[![PyPI version][pypi-version]][pypi-link]
[![Conda-Forge][conda-badge]][conda-link]
[![PyPI platforms][pypi-platforms]][pypi-link]
-->

Pulled out from pybind11, this is a tool to collect release notes from GitHub
pull request descriptions. Early alpha.

## Why?

I think we can all agree on the following:

- Changelogs are really important. They are the most interesting part of the
  package documentation.
- PR authors should write the first draft of changelog entries.
- The release manager should have a chance to edit the entries.
- Changelog entries should not cause merge conflicts.
- Order matters; it should be organized.

However, no current solution addressed all the above concerns:

- GitHub's release drafter is based on PR titles, which is a poor first draft.
- AI summaries aren't terrible for a first draft, but a) burn tokens and b) are
  often based on PR titles (see above).
- Fragment based systems make it hard to edit and polish the final drafts. And
  they are annoying for PR authors.

pybind11 has had a novel system for years that pulled from PR descriptions, and
is manually curated before release. There are some downsides, but they are
small-ish:

- Build around platforms (currently GitHub). Everyone has a description and an
  API, and vendor lock-in isn't really a thing anymore.
- Slop PRs may ignore PR templates. Though that does give you another reason to
  close them, so is that really a downside?

## How?

This is designed around pybind11, but will probably be generalized (via config).
Pin prnotes exactly for now, as required config is still being added.

You need config, like this:

```toml
[tool.prnotes]
repo = "henryiii/prnotes"

[tool.prnotes.input]
regex = '''
^\#+\ Suggested\ changelog\ entry:?\s*$ # Match the heading, colon optional
    (?:\s*<!--.*?-->)?                     # Optionally match one comment
    (?P<content>.*?)                       # Lazily capture content until...
    (?=                                    # Lookahead for one of the following:
        ^(?:-{3,}|_{3,}|\*{3,})\s*$        #   A horizontal rule (---, ___, ***)
      | ^<!--\s*readthedocs                #   A comment starting with 'readthedocs'
      | ^\#\#                              #   A new heading
      | \Z                                 #   End of string
    )
'''

[tool.prnotes.selection]
mode = "labels"
label = "needs changelog"


[tool.prnotes.cats]
mode = "conventional"

[tool.prnotes.cats.entries]
feat = "New Features"
fix = "Bug fixes"
refactor = "Refactoring"
docs = "Documentation"
tests = "Tests"
ci = "CI"
chore = "Other"
unknown = "Uncategorised"
```

You must set:

- `repo`: This is where to pull from. `gh:` or something similar might be
  required soon.
- `token-env`: This is the name of the environment variable to read the GitHub
  token from. Uses `gh auth token` if unset. (Optional)
- `input.regex`: This is how we pull out descriptions, via the `<content>`
  capture group.
- `selection.mode`: Currently only `"labels"`, which only reads PRs with a
  specific label
- `selection.label`: The label to read.
- `cats.mode`: The sorting mechanism, currently `"conventional"` for
  conventional commits.
- `cats:title`: The regex (`<cat>` and `<sub>` needed) for conventional commits
  (has a default).
- `cats.entries`: A dict of conventional commits to heading labels.

Note that conventional comments `()` items are sorted together, with a comment.
`cats` might be renamed `sort`. No formatting control supported yet.

Currently, only markdown output is supported. This way you can keep GitHub
releases and an in-repo changelog in sync.

## Run

To run this, use `uvx`/`uv tool` or `pipx`. Any configuration option above is
also supported on the CLI as an override (replace `.` with `-`). For example,
here's how to run from our own repo (`uv run`) on `pybind11` with a
`$GITHUB_READONLY` environment variable holding a token:

```bash
uv run prnotes --repo pybind/pybind11 --token-env GITHUB_READONLY collect
```

These are the commands:

- `collect`: Collect PRs and print out the changelog
- `show-config`: Dumps the config

## Might change soon

- The name (`prnotes`)
- Some config options
- More config options
- Docs (maybe, this is a command line app)
- Maybe keep `.` in CLI, instead of `-`
- Add tests

<!-- prettier-ignore-start -->
[actions-badge]:            https://github.com/henryiii/prnotes/actions/workflows/ci.yml/badge.svg
[actions-link]:             https://github.com/henryiii/prnotes/actions
[conda-badge]:              https://img.shields.io/conda/vn/conda-forge/prnotes
[conda-link]:               https://github.com/conda-forge/prnotes-feedstock
[pypi-link]:                https://pypi.org/project/prnotes/
[pypi-platforms]:           https://img.shields.io/pypi/pyversions/prnotes
[pypi-version]:             https://img.shields.io/pypi/v/prnotes
[rtd-badge]:                https://readthedocs.org/projects/prnotes/badge/?version=latest
[rtd-link]:                 https://prnotes.readthedocs.io/en/latest/?badge=latest

<!-- prettier-ignore-end -->
