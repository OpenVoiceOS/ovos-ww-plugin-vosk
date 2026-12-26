# Vosk wake word plugin documentation
<!-- agent-hint
covers: the reading order of the documentation pages
source: ovos_ww_plugin_vosk/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Type a wake word in the configuration, and OpenVoiceOS listens for it with Vosk speech recognition. The [README](../README.md) gives the install command and the basic configuration.

| Page | What you get there |
|---|---|
| [How detection works](detection.md) | The audio window, the check interval, the matching rules and how to tune them |
| [Multiple keywords](multiple-keywords.md) | One engine entry that listens for several keywords |
| [Models and languages](models.md) | The model for each language and how to use another model |
| [Use from Python](python.md) | The plugin classes and their methods |
