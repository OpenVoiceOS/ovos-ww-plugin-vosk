# Use from Python
<!-- agent-hint
covers: the two plugin classes, their methods and the audio format
source: ovos_ww_plugin_vosk/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: detection.md, models.md
-->

This page shows how to run the engine on your own audio, for example to test a set of samples on recordings.

## Example

The audio must be 16 kHz, 16-bit, mono PCM.

```python
import wave

from ovos_ww_plugin_vosk import VoskWakeWordPlugin

engine = VoskWakeWordPlugin("hey computer", {"lang": "en"})

with wave.open("speech.wav") as audio:
    while chunk := audio.readframes(2048):
        engine.update(chunk)
        if engine.found_wake_word():
            print("wake word")
```

A check runs only after `time_between_checks` seconds of audio. Thus no check reads the end of a file if that part is shorter than the interval. Add silence to the end of each recording.

## Classes

| Class | Entry point in `opm.wake_word` | Constructor |
|---|---|---|
| `VoskWakeWordPlugin` | `ovos-ww-plugin-vosk` | `VoskWakeWordPlugin(hotword="hey mycroft", config=None)` |
| `VoskMultiWakeWordPlugin` | `ovos-ww-plugin-vosk-multi` | `VoskMultiWakeWordPlugin(hotword="hey xxx", config=None)` |

`config` is the content of one `hotwords` entry. With no `config`, or an empty one, the engine reads the `hotwords` entry whose name is `hotword` in lower case. It does not replace spaces with underscores. If there is no such entry, `VoskWakeWordPlugin` uses the default of each key. `VoskMultiWakeWordPlugin` has no default keywords, so it fails to load with a `KeyError`. See [pull request #49](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/pull/49). Both classes load their models in the constructor. `VoskMultiWakeWordPlugin` also connects to the message bus there.

## Methods

| Method | What it does |
|---|---|
| `update(chunk)` | Adds PCM bytes to the audio window |
| `found_wake_word()` | Runs a check when it is due, and returns `True` for a detection |
| `reset()` | Clears the window, the audio count and the recognizer state |

`VoskWakeWordPlugin.score(transcript, samples, rule)` is a class method. It returns the best score of the samples for one transcript, without audio. Its default `rule` is `fuzzy`, but the engine uses `equals` when the configuration sets no rule.

---
[← Prev](models.md) · [Home](index.md)
