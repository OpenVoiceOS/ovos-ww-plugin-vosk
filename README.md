# Vosk wake word plugin
<!-- agent-hint
covers: what the plugin does, install, the mycroft.conf entry and its keys
source: ovos_ww_plugin_vosk/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin detects a wake word that you type in the configuration. It uses [Vosk](https://alphacephei.com/vosk/) speech recognition to write short pieces of audio as text. Then it compares the text with your phrase. You do not record samples and you do not train a model.

## Install

```bash
uv pip install --prerelease=allow ovos-ww-plugin-vosk
```

Use `--prerelease=allow`, because release 0.1.10 and earlier do not have the rolling audio window that these pages describe.

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The plugin downloads a Vosk model when it loads for the first time, so that start needs internet access.

## Configuration

Add this to `mycroft.conf`:

```json
{
  "listener": {
    "wake_word": "hey_computer"
  },
  "hotwords": {
    "hey_computer": {
      "module": "ovos-ww-plugin-vosk",
      "listen": true
    }
  }
}
```

The entry name gives the phrase: `hey_computer` listens for "hey computer". Write the name with underscores, not spaces. The listener replaces each space with an underscore before it looks for the entry. An entry that is not the wake word, the stand-up word or the stop word also needs `"active": true`.

The plugin reads these keys from the entry:

| Key | Default | Effect |
|---|---|---|
| `samples` | the entry name | The phrases that the transcript is compared with. Write them in lower case. |
| `rule` | `"equals"` | How the transcript is compared with the samples. See [Rules](docs/detection.md#rules). |
| `threshold` | `0.75` | The lowest score that counts as a detection, from 0 to 1. |
| `full_vocab` | `false` | `false` limits the recognizer to the words of the samples. `true` uses all words of the model. |
| `lang` | the global `lang` | Selects the model. See [Models and languages](docs/models.md). |
| `model` | none | A model folder or a model URL. It replaces the model that `lang` selects. |
| `model_folder` | none | Another name for `model`. |
| `time_between_checks` | `1.0` | Seconds of audio between two checks, from 0.2 to 3. |
| `window_seconds` | `2.0` | Seconds of the latest audio that each check reads, at most 3. |
| `debug` | `false` | Writes each transcript to the log at `DEBUG` level. |

Use the `equals` rule while `full_vocab` is `false`. The `fuzzy` rule also accepts text that is close to your phrase. At the default `threshold`, the transcript `computer` matches the sample `hey computer`. Use `fuzzy` only when each word of the samples has three letters or more, and keep `threshold` at 0.75 or above. The other rules can fire on `[unk]`, the token for speech outside your words. [Rules](docs/detection.md#rules) gives the reason.

The package also has the `ovos-ww-plugin-vosk-multi` engine. One entry of this engine listens for [multiple keywords](docs/multiple-keywords.md).

## Documentation

| Page | What you get there |
|---|---|
| [How detection works](docs/detection.md) | The audio window, the check interval, the matching rules and how to tune them |
| [Multiple keywords](docs/multiple-keywords.md) | The `ovos-ww-plugin-vosk-multi` engine, its keys and its limits |
| [Models and languages](docs/models.md) | The model for each language and how to use another model |
| [Use from Python](docs/python.md) | The plugin classes and their methods |
| [OVOS technical manual: change the wake word without training](https://openvoiceos.github.io/beta-technical-manual/change-wake-word-without-training/) | How to set a custom wake word on an OpenVoiceOS device |

## License

Apache-2.0. See [LICENSE](LICENSE).
