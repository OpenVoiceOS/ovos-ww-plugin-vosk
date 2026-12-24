# AGENTS.md

`ovos-ww-plugin-vosk` is an OpenVoiceOS wake word plugin. It compares Vosk transcripts of a rolling audio window with typed phrases.

## Map

| Path | Content |
|---|---|
| `ovos_ww_plugin_vosk/__init__.py` | All code: match rules, model download, audio window, both engines |
| `ovos_ww_plugin_vosk/version.py` | Version. The release workflow writes it. Do not edit it. |
| `pyproject.toml` | Dependencies and the two `opm.wake_word` entry points |
| `test/` | Tests and WAV fixtures |
| `docs/` | User documentation and `check_examples.py` |
| `.github/workflows/` | Callers of the OpenVoiceOS `gh-automations` workflows, and `conventional-label.yml`, which labels pull requests |

## Setup and commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v                 # build_tests.yml
.venv/bin/pytest test --cov=ovos_ww_plugin_vosk   # coverage.yml, needs pytest-cov
ruff check .                             # lint.yml
python3 docs/check_examples.py           # docs against the source
```

The tests that build an engine download the small English model on the first run. `test/test_grammar.py` needs no model.

## Rules that the tests enforce

- The check interval counts audio bytes, not calls, for each chunk size.
- A check reads the latest `window_seconds` of audio.
- `time_between_checks` has a floor of 0.2 seconds, with a warning.
- A window shorter than the interval is raised to it. The warning appears only if the user set the window.
- One utterance gives one detection.
- `reset()` clears the buffer, the byte count and the recognizer.
- The multi engine decodes the window one time for each language.
- The grammar keeps accented samples as written (`ensure_ascii=False`).
- `hey mycroft` in `test/fixtures/wakeword.wav` is detected, and `command.wav` is not.

`opm-check.yml` requires that OPM finds, imports and validates the plugin.

## Documentation

`docs/check_examples.py` compares the key tables, rules, models, entry points, JSON blocks and the Python example with the source. Run it after a change to a config key, a default, a rule, a model URL or an entry point.
