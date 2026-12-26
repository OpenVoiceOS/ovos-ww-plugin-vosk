# Multiple keywords
<!-- agent-hint
covers: the ovos-ww-plugin-vosk-multi engine, its keys, wake from sleep and its limits
source: ovos_ww_plugin_vosk/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: detection.md, models.md
-->

The `ovos-ww-plugin-vosk-multi` engine listens for several keywords with one configuration entry. It uses one recognizer for each language.

## Example

```json
{
  "listener": {
    "wake_word": "my_keywords"
  },
  "hotwords": {
    "my_keywords": {
      "module": "ovos-ww-plugin-vosk-multi",
      "listen": true,
      "keywords": {
        "hey_computer": {"samples": ["hey computer", "hey computed"]},
        "hey_jarvis": {},
        "wake_up": {"wakeup": true}
      }
    }
  }
}
```

The engine listens for "hey computer", "hey jarvis" and "wake up". The listener sees one wake word, `my_keywords`. Thus each keyword has the same effect, which the entry sets. The `wakeup` keyword is the one exception.

Here `my_keywords` is the wake word, so the default `hey_mycroft` entry stays off unless you set `"active": true` on it.

## Entry keys

| Key | Default | Effect |
|---|---|---|
| `keywords` | `{}` | The keywords. The engine needs at least one. |
| `lang` | the global `lang` | The language of the keywords that set no `lang` |
| `full_vocab` | `false` | `true` uses all words of each model |
| `debug` | `false` | Writes each transcript to the log at `DEBUG` level |
| `time_between_checks` | `1.0` | Seconds of audio between two checks |
| `window_seconds` | `2.0` | Seconds of the latest audio that each check reads |

This engine does not read `model`, `samples`, `rule` or `threshold` from the entry. [How detection works](detection.md) gives the limits of the two time keys.

## Keyword keys

Each keyword has a name and its own settings.

| Key | Default | Effect |
|---|---|---|
| `samples` | the keyword name | The phrases for this keyword, with spaces in place of `_` and `-` in the default |
| `rule` | `"equals"` | One of the [rules](detection.md#rules) |
| `threshold` | `0.75` | The lowest score that counts as a detection |
| `lang` | the entry `lang` | Selects the model for this keyword |
| `wakeup` | `false` | `true` makes the keyword wake the listener from sleep mode |

The engine tests the keywords in the order of the configuration. It stops at the first match.

## Wake from sleep

A keyword with `"wakeup": true` sends the `recognizer_loop:wake_up` message on the message bus. It does not report a wake word, so no speech recognition starts. ovos-dinkum-listener leaves sleep mode when it receives this message. The entry needs `"listen": true`, or it must be the wake word, so that the listener gives it audio in sleep mode.

## Languages

Set `lang` on a keyword in another language. See [Models and languages](models.md) for the codes that select a model.

```json
{
  "listener": {
    "wake_word": "my_keywords"
  },
  "hotwords": {
    "my_keywords": {
      "module": "ovos-ww-plugin-vosk-multi",
      "listen": true,
      "lang": "en",
      "keywords": {
        "hey_computer": {},
        "computador": {"lang": "pt", "samples": ["computador", "[unk]"]}
      }
    }
  }
}
```

## Limits

- At least one keyword must use the entry `lang`. If none does, the engine fails to load with a `KeyError`. To use only Portuguese keywords, set the entry `lang` to `pt`. See [pull request #49](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/pull/49).
- The engine adds `[unk]` to the grammar of the entry `lang` only. In another language, the recognizer can write any speech as one of your keywords. Add `[unk]` to the `samples` of one keyword of that language, as in the example, and keep the `equals` rule for that keyword. As an alternative, set `full_vocab` to `true`. See [pull request #49](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/pull/49).
- Use one entry of this engine. All entries in one listener share the recognizers. For a language that two entries use, the second entry gets the grammar of the first one. The recognizers stay in memory until the listener process stops. After you change the keywords or `full_vocab`, restart OpenVoiceOS. See [pull request #49](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/pull/49).
- This engine downloads its models by `lang` only, so you cannot give it your own model.

---
[← Prev](detection.md) · [Home](index.md) · [Next →](models.md)
