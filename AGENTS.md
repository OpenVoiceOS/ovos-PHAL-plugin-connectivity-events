# AGENTS.md

ovos-PHAL-plugin-connectivity-events is a PHAL plugin.
It checks the network and internet connection and reports the result on the messagebus.

## Map

| Path | Content |
|---|---|
| `ovos_phal_plugin_connectivity_events/__init__.py` | The whole plugin: `ConnectivityState` and `ConnectivityEvents` |
| `ovos_phal_plugin_connectivity_events/version.py` | Version block, written by the release workflows |
| `pyproject.toml` | Package metadata and the `opm.phal` entry point |
| `test/test_connectivity_events.py` | The messages of `update_state` for six changes of state |
| `test/test_ci_triggers.py` | The workflow triggers for `dev` |
| `readme.md` | The README, named in `pyproject.toml` |
| `docs/` | The docs pages and `check_examples.py` |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
```

## Test and lint

| Workflow in `.github/workflows/` | Local command |
|---|---|
| `build-tests.yml` | `.venv/bin/pytest test -v` |
| `coverage.yml` | `.venv/bin/pytest test/ --cov=ovos_phal_plugin_connectivity_events` (needs `pytest-cov`, in the `test` extra) |
| `lint.yml` | `ruff check . --exclude _gh_automations` |

No workflow runs the docs check. Run it after a change to the source or the docs:

```bash
python3 docs/check_examples.py
```

## Rules

- `build-tests.yml`, `coverage.yml`, `license_check.yml`, `lint.yml`, `opm-check.yml`, `pip_audit.yml` and `repo-health.yml` run on each push to `dev`. `test/test_ci_triggers.py` enforces this.
- `test/test_connectivity_events.py` fixes the messages of six changes of state. It sets `disable_scheduled_checks`, so it does no network access.
- Do not edit `version.py` or `CHANGELOG.md`. The release workflows write them.
- The entry point name is `ovos-phal-plugin-connectivity-events`. The name that the class gives to `PHALPlugin` has `PHAL` in capital letters. ovos-PHAL reads the configuration entry under the entry point name. When that entry is missing or empty, `PHALPlugin` reads the entry under the capital name. The `enabled` key under that name has no effect.
- `PHALPlugin.__init__` starts the thread, so `run()` can start before `__init__` of this class ends.
