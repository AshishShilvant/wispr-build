"""Tests for the offline scam checker.

Covers: the 6 demo samples, the exploratory-testing findings from 27 Nov
(BUG-1, BUG-3, BUG-4, ENH-5), safe cases, and accepted trade-offs.
"""
import pytest

from checker import classify, detect_language, SCAM, SUSPICIOUS, LIKELY_SAFE


# ---------- The 6 demo samples (must never break: judges click these) ----------
@pytest.mark.parametrize("text, expected_category, expected_verdict, expected_lang", [
    ("मला… एक मेसेज आलाय. रिफंडसाठी पिन टाका म्हणतायत. मी पिन टाकू का?",
     "REFUND_PIN", SCAM, "marathi"),
    ("फोन आला होता… लाईट बिल भरलं नाही तर आज रात्री वीज कापणार म्हणतायत. मी आत्ताच पैसे भरू का?",
     "KYC_OR_BILL_THREAT", SCAM, "marathi"),
    ("मला… लॉटरी लागली असा मेसेज आलाय. बक्षीस घेण्यासाठी आधी पाचशे रुपये भरा म्हणतायत. हे खरं आहे की खोटं?",
     "PRIZE_OR_JOB", SCAM, "marathi"),
    ("मी भाजीवाल्याला पन्नास रुपये पाठवतोय. बरोबर आहे ना?",
     "LIKELY_SAFE", LIKELY_SAFE, "marathi"),
    ("Ek collect request aaya hai… do hazaar ka. Accept karu… ya nahi?",
     "COLLECT_REQUEST", SCAM, "hinglish"),
    ("Bank wale ka phone aaya tha… AnyDesk download karne bola. Kya karu?",
     "REMOTE_APP", SCAM, "hinglish"),
    ("मला… रिफंडचा मेसेज आलाय. रिफंड मिळवण्यासाठी आधी थोडे पैसे भरा म्हणतायत. भरू का?", "PAY_TO_RECEIVE", SCAM, "marathi"),
    ("मला… एक लिंक आलीय. त्यावर क्लिक केलं तर पाचशे रुपये कॅशबॅक मिळेल म्हणतायत. क्लिक करू का?", "LINK_REWARD", SCAM, "marathi"),
    ("मला… मेसेज आलाय, माझ्या मुलाचा ॲक्सिडेंट झालाय. लगेच पैसे पाठवा म्हणतायत. पाठवू का?", "FAMILY_EMERGENCY", SCAM, "marathi"),
    ("मला बँकेचा मेसेज आलाय, खात्यात पैसे जमा झालेत. चेक करायला लिंकवर क्लिक करा म्हणतायत. करू का?", "BANK_LINK", SCAM, "marathi"), 
])
def test_demo_samples(text, expected_category, expected_verdict, expected_lang):
    result = classify(text)
    assert result.category == expected_category
    assert result.verdict == expected_verdict
    assert result.language == expected_lang


# ---------- Scams found in exploratory testing (27 Nov) ----------
def test_bug1_refund_asking_for_money_is_never_safe():
    # BUG-1 (fixed): "pay money for a refund" used to come back as LIKELY_SAFE
    result = classify("मला मेसेज आलाय, रिफंडसाठी पैसे टाका म्हणत आहे")
    assert result.verdict != LIKELY_SAFE


def test_bug3_account_block_in_devanagari_is_a_scam():
    # BUG-3: speech-to-text writes "अकाउंट" in Devanagari; it was missed
    result = classify("बँक अकाउंट ब्लॉक होईल असा मेसेज आलाय")
    assert result.verdict == SCAM
    assert result.category == "KYC_OR_BILL_THREAT"


def test_cashback_in_devanagari_is_recognised():
    result = classify("मला एक लिंक आली आहे, त्याच्यावर क्लिक करून कॅशबॅक मिळेल म्हणतायत")
    assert "cashback" in result.matched


@pytest.mark.parametrize("text, expected_category", [
    ("बँकेतून फोन आला, केवायसी अपडेट करा नाहीतर खाते बंद होईल म्हणाले", "KYC_OR_BILL_THREAT"),
    ("मला एक कलेक्ट रिक्वेस्ट आली आहे, स्वीकारू का?", "COLLECT_REQUEST"),
    ("स्क्रीन शेअर करा असं बँकवाले सांगतायत", "REMOTE_APP"),
    ("नोकरीसाठी आधी ₹2000 फी भरायला सांगितली आहे", "PRIZE_OR_JOB"),
])
def test_marathi_scams_from_session(text, expected_category):
    result = classify(text)
    assert result.verdict == SCAM
    assert result.category == expected_category


# ---------- Safe messages must stay safe (no false alarms) ----------
@pytest.mark.parametrize("text", [
    "मी दूधवाल्याला ₹200 पाठवले",
    "माझं वीज बिल भरलं",
])
def test_normal_payments_are_safe(text):
    assert classify(text).verdict == LIKELY_SAFE


# Risky words with no "you'll receive money" story stay amber
@pytest.mark.parametrize("text", [
    "मला एक ओटीपी आला आहे",
    "दुकानात क्यूआर कोड स्कॅन करायचा आहे",
    "मी माझा पिन कोणालाही सांगत नाही",   # DEC-11: accepted trade-off
])
def test_risky_words_are_never_safe(text):
    assert classify(text).verdict == SUSPICIOUS


# ---------- BUG-4: Hindi written in Devanagari must be detected as Hinglish ----------
@pytest.mark.parametrize("text, expected", [
    ("मुझे एक लिंक आया है, ओटीपी बताओ बोल रहे हैं", "hinglish"),
    ("मला एक लिंक आली आहे", "marathi"),
    ("Ek collect request aaya hai", "hinglish"),
])
def test_language_detection(text, expected):
    assert detect_language(text) == expected


# ---------- ENH-5: empty or too-short input asks the user to try again ----------
@pytest.mark.parametrize("text", ["", "   ", "हॅलो"])
def test_empty_or_short_input_asks_to_retry(text):
    result = classify(text)
    assert result.category == "RETRY"


# ENH-7 / ENH-8: paying or acting to receive money, or a link for a reward, is a scam
@pytest.mark.parametrize("text, category", [
    ("मला मेसेज आलाय, रिफंडसाठी पैसे टाका म्हणत आहेत", "PAY_TO_RECEIVE"),
    ("कॅशबॅक मिळवण्यासाठी हा QR स्कॅन करा", "PAY_TO_RECEIVE"),
    ("रिफंड जमा करण्यासाठी OTP सांगा म्हणाले", "PAY_TO_RECEIVE"),
    ("मला एक लिंक आली आहे, त्याच्यावर क्लिक करून कॅशबॅक मिळेल म्हणतायत", "LINK_REWARD"),
    ("पैसे मिळवण्यासाठी ओटीपी सांगा म्हणतायत", "PAY_TO_RECEIVE"),
    ("क्यूआर कोड स्कॅन करा, पैसे जमा होतील म्हणतायत", "PAY_TO_RECEIVE"),
    ("रिफंड मिळवण्यासाठी आधी दहा रुपये पाठवा म्हणतायत", "PAY_TO_RECEIVE"),
    ("कॅशबॅक मिळेल, आधी पन्नास रुपये भरा म्हणाले", "PAY_TO_RECEIVE"),
], ids=["refund_pay_money", "cashback_qr", "refund_otp", "link_cashback", "otp_to_receive", "qr_to_receive", "refund_send_rupees", "cashback_pay_rupees"])

def test_pay_or_link_to_receive_is_scam(text, category):
    result = classify(text)
    assert result.verdict == SCAM
    assert result.category == category


# Guard rails: ordinary payments and refunds must NOT be flagged as scams
@pytest.mark.parametrize("text", [
    "मी दूधवाल्याला दोनशे रुपये पाठवले",
    "मला दुकानदाराकडून रिफंड मिळाला",
], ids=["paid_milkman", "refund_received"])
def test_ordinary_refund_talk_is_not_scam(text):
    assert classify(text).verdict != SCAM


# ---------- ENH-14: family-emergency scam (real-user test U6, 30 Nov) ----------
# Someone else asks the user to send money + a relative-in-trouble story = scam
@pytest.mark.parametrize("text", [
    "मला मेसेज आला होता की माझ्या मुलाचा ॲक्सिडेंट झाला आहे. पैसे पाठवायला सांगत आहेत. काय करू?",  # U6 exact
    "तुमचा मुलगा हॉस्पिटलमध्ये आहे, लगेच पैसे पाठवा म्हणाले",
    "पोलीस स्टेशनमधून फोन आला, मुलगा अडकला आहे, पैसे पाठवा म्हणतायत",
    "Mere bete ka accident ho gaya, hospital mein hai, paise bhejne bola",
], ids=["U6_accident_mr", "hospital_mr", "police_stuck_mr", "accident_hinglish"])
def test_family_emergency_is_scam(text):
    result = classify(text)
    assert result.verdict == SCAM
    assert result.category == "FAMILY_EMERGENCY"


# Someone else asking for money, even with no story, must never be green
@pytest.mark.parametrize("text", [
    "पैसे पाठवायला सांगत आहेत, पाठवू का?",
    "Koi phone pe paise bhejne bol raha hai",
], ids=["asked_to_send_mr", "asked_to_send_hinglish"])
def test_third_party_asking_for_money_is_never_safe(text):
    assert classify(text).verdict != LIKELY_SAFE


# ---------- ENH-12 / ENH-13: link wrapped in a banking pretext (real-user tests U2, U3, U5) ----------
@pytest.mark.parametrize("text, category", [
    ("मुझे एक मेसेज आया है की मेरे बँक अकाउंट मे कुछ पैसे जमा हुए है अगर मुझे वो चेक करना है तो एक लिंक दिया गया है जिसमे मुझे क्लिक करना है क्या मैं इसको क्लिक करू", "BANK_LINK"),
    ("मला एक मेसेज आला आहे माझ्या ज्या बँकेमध्ये माझं खातं आहे त्या बँकेकडून की माझ्या अकाउंटमध्ये काही रक्कम जमा झाली आहे. ती रक्कम चेक करण्यासाठी त्यांनी त्याच्यामध्ये खाली एक लिंक दिली आहे. या लिंकवरती क्लिक करून", "BANK_LINK"),
    ("मेरी बँक से मुझे एक मेसेज आया है की मैंने अपना डेबिट कार्ड बंद करवाने के लिए रिक्वेस्ट डाली है अगर मैंने ये रिक्वेस्ट नही डाली है तो एक लिंक शेअर की गई है जिसमे मुझे क्लिक करना करना है उस लिंक पे मैं क्लिक करू", "BANK_LINK"),
    ("तुमचं डेबिट कार्ड बंद होईल, ओटीपी सांगा म्हणाले", "KYC_OR_BILL_THREAT"),
], ids=["U2_credited_link_hi", "U3_credited_link_mr", "U5_card_closure_link_hi", "card_block_no_link_mr"])
def test_bank_pretext_scams(text, category):
    result = classify(text)
    assert result.verdict == SCAM
    assert result.category == category


# Guard rails: bank talk without a link, or a link without bank talk, must NOT be red
@pytest.mark.parametrize("text", [
    "बँकेने मला स्टेटमेंट पाठवलं आहे",
    "मुलीने मला यूट्यूबची लिंक पाठवली आहे",
], ids=["bank_statement_no_link", "family_link_no_bank"])
def test_bank_or_link_alone_is_not_scam(text):
    assert classify(text).verdict != SCAM


def test_hindi_full_stop_does_not_hide_marker_word():
    # STT ends Hindi sentences with "।" — the last word must still count
    from checker import detect_language
    assert detect_language("मी दुकानवर सब्जीचे पैसे दे रहा हूं।") == "hinglish"


# BUG-19: silence must get the default Marathi retry, not Hindi
@pytest.mark.parametrize("text", ["", "   ", " . "])
def test_silence_defaults_to_marathi(text):
    result = classify(text)
    assert result.category == "RETRY"
    assert result.language == "marathi"
