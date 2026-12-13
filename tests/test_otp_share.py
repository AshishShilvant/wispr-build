import pytest
from checker import classify, SCAM, SUSPICIOUS

@pytest.mark.parametrize("text", [
    "The bank called. They asked me to share my OTP to unblock the account.",
    "बँकेतून फोन आला, ओटीपी सांगा म्हणाले",
    "bank wale bol rahe hain OTP batao",
    "बैंक से फोन आया, ओटीपी बताओ बोला",
    "मला ओ टी पी शेअर करायला सांगितलं",
    "दे आस्क्ड मी टू शेअर माय ओ टी पी",
])
def test_asked_to_share_otp_is_scam(text):
    assert classify(text).verdict == SCAM

@pytest.mark.parametrize("text", [
    "मला एक ओटीपी आला आहे",
    "मला एक ओ टी पी आला आहे",
    "I got an OTP on my phone",
])
def test_just_receiving_otp_stays_amber(text):
    assert classify(text).verdict == SUSPICIOUS