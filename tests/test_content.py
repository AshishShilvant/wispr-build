"""Content tests: every reply and every sample must have its audio file.
A missing file means silence in the demo, so catch it before judges do."""
import pytest

from content import REPLIES, SAMPLES, AUDIO_DIR, SAMPLES_DIR, LANG_SUFFIX


@pytest.mark.parametrize("category, language", list(REPLIES.keys()))
def test_every_reply_has_audio(category, language):
    audio = AUDIO_DIR / f"{category.lower()}_{LANG_SUFFIX[language]}.mp3"
    assert audio.exists(), f"Missing reply audio: {audio.name}"


@pytest.mark.parametrize("sample", SAMPLES, ids=[s["file"] for s in SAMPLES])
def test_every_sample_has_audio(sample):
    assert (SAMPLES_DIR / sample["file"]).exists()


# ---------- Every checker category must have a Marathi reply ----------
# Guards against a new rule (e.g. ENH-14 FAMILY_EMERGENCY) crashing the app
# with a KeyError because its reply text was never added.
def test_every_rule_category_has_a_marathi_reply():
    from checker import RULES
    from content import REPLIES
    categories = {category for category, _, _ in RULES}
    missing = [c for c in categories if (c, "marathi") not in REPLIES]
    assert missing == [], f"No Marathi reply for: {missing}"


# ---------- Every reply must also exist in Hinglish ----------
# Without this, a Hindi speaker silently gets a Marathi reply (fallback).
def test_every_reply_has_a_hinglish_version():
    marathi = {category for category, language in REPLIES if language == "marathi"}
    missing = sorted(c for c in marathi if (c, "hinglish") not in REPLIES)
    assert missing == [], f"No Hinglish reply for: {missing}"


# ---------- Guard rail: each language gets its own reply ----------
# Adding Hinglish must never change what a Marathi speaker hears.
@pytest.mark.parametrize("category",
    sorted({c for c, lang in REPLIES if lang == "marathi"}))
def test_each_language_gets_its_own_reply(category):
    from content import get_reply
    mr_text, _ = get_reply(category, "marathi")
    assert mr_text == REPLIES[(category, "marathi")]
    if (category, "hinglish") in REPLIES:
        hi_text, _ = get_reply(category, "hinglish")
        assert hi_text == REPLIES[(category, "hinglish")]
        assert hi_text != mr_text