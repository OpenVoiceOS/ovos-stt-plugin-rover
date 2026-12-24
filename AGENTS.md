# AGENTS.md

This repository is an OVOS STT plugin. It runs several STT plugins and combines their transcripts with a ROVER word vote.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_stt_plugin_rover/__init__.py` | `ROVERSTT`: configuration, backend threads, time limit, languages |
| `ovos_stt_plugin_rover/rover.py` | `ROVER`, `WeightedROVER`, `IterativeROVER`: alignment and vote |
| `ovos_stt_plugin_rover/version.py` | The version block that the release workflows write |
| `setup.py` | Package metadata and the `opm.stt` entry point `ovos-stt-plugin-rover` |
| `requirements.txt` | Runtime dependencies that `setup.py` reads |
| `docs/` | User pages, and `check_examples.py` |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . numpy
```

`rover.py` imports NumPy, and `requirements.txt` does not list it (issue #14).

## Test and lint

The repository has no test suite, and no workflow runs a lint step.

`.github/workflows/build_tests.yml` runs on each push with Python 3.11. It installs `build`, `wheel` and system packages. Then it runs these steps:

```bash
python setup.py sdist
python setup.py sdist bdist_wheel
pip install .
```

The workflow does not import the package, so a missing dependency passes it.

This command compares the tables in the README and `docs/` with the source. No workflow runs it, so run it after each change to the code or to those pages.

```bash
python3 docs/check_examples.py
```

## Rules

- Open pull requests against `dev`.
- A merge into `dev` publishes an alpha (`release_workflow.yml`). A push to `master` publishes a stable release (`publish_stable.yml`).
- The release workflows write `version.py` and `CHANGELOG.md`. Do not edit them by hand.
- A new configuration key, `algo` value or start error needs a row in the matching table of the README or `docs/`.
