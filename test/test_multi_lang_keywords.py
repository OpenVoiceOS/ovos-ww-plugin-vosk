"""The multi-keyword plugin with keywords in other languages, and next to a second plugin.

The audio arrives as the listener sends it: 4096-byte chunks, 128 ms each.
"""
import wave
from pathlib import Path

import pytest

import ovos_ww_plugin_vosk
from ovos_ww_plugin_vosk import VoskMultiWakeWordPlugin

FIXTURES = Path(__file__).parent / "fixtures"
CHUNK_BYTES = 4096


def _keyword(phrase: str, lang: str = "en-us") -> dict:
    return {"keywords": {phrase.replace(" ", "_"): {"lang": lang, "samples": [phrase], "rule": "equals"}}}


def _detections(plugin: VoskMultiWakeWordPlugin, clip: str) -> int:
    with wave.open(str(FIXTURES / clip)) as wf:
        pcm = bytes(16000) + wf.readframes(wf.getnframes()) + bytes(96000)
    count = 0
    for i in range(0, len(pcm), CHUNK_BYTES):
        plugin.update(pcm[i:i + CHUNK_BYTES])
        count += plugin.found_wake_word()
    return count


@pytest.fixture(autouse=True)
def pt_device(monkeypatch):
    monkeypatch.setattr(ovos_ww_plugin_vosk, "get_mycroft_bus", lambda: None)
    monkeypatch.setattr(ovos_ww_plugin_vosk, "Configuration", lambda: {"lang": "pt-PT"})


def test_keyword_in_another_language_than_the_device():
    plugin = VoskMultiWakeWordPlugin("multi", _keyword("hey computer"))
    assert plugin.lang == "pt-PT"
    assert _detections(plugin, "hey_computer.wav") == 1


@pytest.mark.parametrize("clip", ["command.wav", "portuguese.wav"])
def test_other_speech_is_not_decoded_as_the_keyword(clip):
    """The device language has a keyword too, so the plugin builds, and the
    English grammar is not the one of the default language."""
    config = {"keywords": {**_keyword("olá computador", "pt-pt")["keywords"],
                           **_keyword("hey computer")["keywords"]}}
    assert _detections(VoskMultiWakeWordPlugin("multi", config), clip) == 0


def test_a_second_plugin_hears_its_own_keyword():
    """A hotword reload builds a new plugin in the same process."""
    first = VoskMultiWakeWordPlugin("first", {"lang": "en-us", **_keyword("wake up")})
    second = VoskMultiWakeWordPlugin("second", {"lang": "en-us", **_keyword("hey computer")})
    assert first.model.get_engine("en-us") is not second.model.get_engine("en-us")
    assert _detections(first, "hey_computer.wav") == 0
    assert _detections(second, "hey_computer.wav") == 1
