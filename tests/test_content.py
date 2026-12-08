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