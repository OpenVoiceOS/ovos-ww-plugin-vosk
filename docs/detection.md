# How detection works
<!-- agent-hint
covers: the audio window, the check interval, the matching rules, tuning and reset
source: ovos_ww_plugin_vosk/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: multiple-keywords.md, models.md
-->

This page tells you when the plugin reads audio and when it reports a wake word. Use it to tune a wake word that fires too often or not at all.

## From audio to detection

The listener gives the plugin 16 kHz, 16-bit, mono audio in chunks. The plugin keeps the latest `window_seconds` of that audio.

```mermaid
flowchart TD
    A[Audio chunk] --> B[Keep the latest window_seconds]
    B --> C{time_between_checks of audio since the last check?}
    C -->|no| A
    C -->|yes| D[Vosk writes the window as text]
    D --> E{Score of the rule at or above threshold?}
    E -->|no| A
    E -->|yes| F[Report the wake word and clear the window]
```

*Diagram:* each audio chunk enters the window. A check runs after enough audio, and a score at or above the threshold gives a detection.

The plugin does not report a detection when the transcript is empty or is only `[unk]`. `[unk]` is the token for speech outside the sample words.

## Check interval and window

For the check interval, the plugin counts the audio that arrives, not the number of chunks.

- `time_between_checks` is 1.0 second by default. The plugin raises a value below 0.2 to 0.2 and logs a warning. It lowers a value above 3 to 3.
- `window_seconds` is 2.0 seconds by default, and 3 at most. The plugin raises a value below `time_between_checks` to `time_between_checks`. It logs a warning if you set the key.

A window longer than the interval makes the checks overlap. Thus a phrase that crosses a check boundary can be whole in the next check. A window equal to the interval gives almost no overlap.

A short interval runs more checks and uses more CPU. A long window also uses more CPU for each check. Each wake word must fit in 3 seconds, the longest window.

After a detection the plugin clears the window, so one utterance gives one detection.

## Samples

The plugin compares each transcript with each entry in `samples` and keeps the best score. With no `samples` key, the sample is the entry name, with spaces in place of `_` and `-`.

The recognizer writes only words that its model knows. A word outside that vocabulary cannot be in a transcript. Add the spellings that the recognizer writes for your phrase. For example, add `hey microsoft` to the samples of `hey mycroft`.

The plugin changes the samples to lower case for the comparison only. It gives the samples to Vosk as you write them, so write them in lower case.

```json
{
  "listener": {
    "wake_word": "hey_computer"
  },
  "hotwords": {
    "hey_computer": {
      "module": "ovos-ww-plugin-vosk",
      "listen": true,
      "samples": ["hey computer", "hey computed"],
      "rule": "equals",
      "debug": true
    }
  }
}
```

## Rules

The `rule` key selects how a sample and the whole transcript give a score.

| Rule | Score |
|---|---|
| `equals` | 1 if the transcript is the sample, else 0 |
| `contains` | 1 if the sample is in the transcript, else 0 |
| `starts` | 1 if the transcript starts with the sample, else 0 |
| `ends` | 1 if the transcript ends with the sample, else 0 |
| `fuzzy` | The similarity of the two texts, from 0 to 1 |
| `token_sort_ratio` | The similarity after both texts have their words in sorted order |
| `token_set_ratio` | A similarity that compares the sets of words |
| `partial_token_sort_ratio` | The `token_sort_ratio` of the best matching part |
| `partial_token_set_ratio` | The `token_set_ratio` of the best matching part |

A score at or above `threshold` is a detection. A rule name outside this table gives the score 0, so the wake word never fires.

### Rules and the `[unk]` token

The plugin adds `[unk]` to the sample list of the `ovos-ww-plugin-vosk` engine. With `full_vocab` set to `false`, a transcript can hold `[unk]` together with other words. The `contains`, `starts` and `ends` rules can then match the sample `[unk]` and report the wake word. The set and partial ratios score a part of the transcript, so they can do the same. At the default `threshold`, `fuzzy` and `token_sort_ratio` also match `[unk]` when the only other word of the transcript has one or two letters, for example `up [unk]`. A lower `threshold` lets them match `[unk]` next to longer words. See [issue #60](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/issues/60).

With `full_vocab` set to `false`, use `equals`. Use `fuzzy` only when each word of the samples has three letters or more, and keep `threshold` at 0.75 or above. If you need another rule, set `full_vocab` to `true`.

At the default `threshold`, `fuzzy` and `token_sort_ratio` also match a large part of a phrase. For example, the transcript `computer` scores 0.8 against the sample `hey computer`. If one word of the phrase must not fire, use `equals`, or raise `threshold` above the score of that word.

## See what the recognizer hears

Set `debug` to `true` and set the listener log level to `DEBUG`. The log then shows a `TRANSCRIPT:` line for each check that hears something. The `ovos-ww-plugin-vosk-multi` engine writes `TRANSCRIPT <lang>:` instead, one line for each keyword that it tests. Copy the spellings of your phrase into `samples`.

## Reset

`reset()` clears the window, the audio count of the check interval and the recognizer state.

---
[← Prev](index.md) · [Home](index.md) · [Next →](multiple-keywords.md)
