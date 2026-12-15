import pytest
from checker import classify, SUSPICIOUS, LIKELY_SAFE

@pytest.mark.parametrize("text", [
    "हे, आय रिसीव्ड अ मेसेज फ्रॉम माय फ्रेंड आशिष आस्किंग मी ₹5000 बिकॉज ही लॉस्ट हिज कार्ड. आय नो आशिष फॉर 10 इयर्स, बट आय डोन्ट नो इट्स रियली हिम. मेबी हिम. शुड आय हेल्प हिम?",
    "I got a message from my friend asking me for 5000 rupees because he lost his card",
])
def test_someone_asking_for_money_in_english_is_never_green(text):
    assert classify(text).verdict == SUSPICIOUS

@pytest.mark.parametrize("text", [
    "मी दूधवाल्याला ₹200 पाठवले",
    "I am paying 200 rupees to the milkman",
])
def test_paying_yourself_stays_green(text):
    assert classify(text).verdict == LIKELY_SAFE

def test_accident_spelled_with_separate_vowel_sign_is_scam():
    # Same words as a 🛑 take; Sarvam wrote अॅ (two characters) instead of ॲ
    text = "मला मेसेज आला आहे. माझ्या मुलाचा अॅक्सिडेंट झाला आहे. लगेच पैसे पाठवायला सांगितलं आहे. पाठवू का?"
    result = classify(text)
    assert result.verdict == "SCAM"
    assert result.category == "FAMILY_EMERGENCY"    