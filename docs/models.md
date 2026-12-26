# Models and languages
<!-- agent-hint
covers: the model that each language selects, other models and the model folder
source: ovos_ww_plugin_vosk/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: detection.md, python.md
-->

This page tells you which Vosk model the plugin loads for each language, and how to use a different model.

## Model by language

The plugin takes the part of `lang` before the first `-`, in lower case. That code selects the model.

| `lang` | Model that the plugin downloads |
|---|---|
| `pt-PT` | `vosk-model-small-pt-0.3` |
| `pt-BR` | `vosk-model-small-pt-0.3` |
| `es-CO` | `vosk-model-small-es-0.3` |
| `fr-FR` | `vosk-model-small-fr-pguyot-0.3` |
| `it-IT` | `vosk-model-small-it-0.22` |
| `de-DE` | `vosk-model-small-de-0.15` |
| `nl-NL` | `vosk-model-nl-spraakherkenning-0.6-lgraph` |
| `da-DK` | not supported |
| `kab` | not supported |
| `hi-IN` | not supported |
| `bn-IN` | not supported |
| `mwr` | not supported |
| `ar` | `vosk-model-ar-mgb2-0.4` |
| `ca` | `vosk-model-small-ca-0.4` |
| `cn` | `vosk-model-small-cn-0.3` |
| `en` | `vosk-model-small-en-us-0.15` |
| `en-IN` | `vosk-model-small-en-us-0.15` |
| `fa` | `vosk-model-small-fa-0.5` |
| `gr` | `vosk-model-el-gr-0.7` |
| `ru` | `vosk-model-small-ru-0.15` |
| `tl` | `vosk-model-tl-ph-generic-0.6` |
| `tr` | `vosk-model-small-tr-0.3` |
| `vn` | `vosk-model-small-vn-0.3` |
| `el-GR` | not supported |
| `vi-VN` | not supported |
| `zh-CN` | not supported |

A language that is not supported has no model for its code, so the engine fails to load with `FileNotFoundError`. Set `model` to use a model for such a language.

Three codes are not the usual language codes. For Chinese, Greek and Vietnamese, set `lang` to `cn`, `gr` or `vn`. See [issue #61](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/issues/61).

The source also has an Indian English model, `vosk-model-small-en-in-0.4`. `lang` cannot select it, because `en-IN` becomes `en`. Set `model` to use it. See [issue #61](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk/issues/61).

## Use another model

Set `model` to the path of an unpacked model folder, or to the URL of a model archive. A URL starts with `http`. The archive is a `.zip` file or a `tar` file.

```json
{
  "listener": {
    "wake_word": "hey_computer"
  },
  "hotwords": {
    "hey_computer": {
      "module": "ovos-ww-plugin-vosk",
      "listen": true,
      "model": "https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip"
    }
  }
}
```

The [Vosk model list](https://alphacephei.com/vosk/models) shows the published models. The [`lang2modelurl` method](../ovos_ww_plugin_vosk/__init__.py) holds the URLs that the plugin uses. It also lists larger models, which the plugin does not select. Set `model` to use one of them.

The `ovos-ww-plugin-vosk-multi` engine does not read `model`.

## Where the models go

The plugin unpacks a downloaded model into `vosk/<archive name>` in the XDG data folder. With no `XDG_DATA_HOME`, that folder is `~/.local/share`. The plugin does not download a model again while its folder exists.

---
[← Prev](multiple-keywords.md) · [Home](index.md) · [Next →](python.md)
