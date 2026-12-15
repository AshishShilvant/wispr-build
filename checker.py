"""Offline scam checker for Jara Thamba.

Pure Python: no API key or internet needed. Used directly in demo mode,
and as the fallback when the AI classifier is unavailable.
"""
import re
from dataclasses import dataclass, field

SCAM, SUSPICIOUS, LIKELY_SAFE, RETRY = "SCAM", "SUSPICIOUS", "LIKELY_SAFE", "RETRY"

# Speech-to-text often writes the same word in different ways.
# Map every variant to one canonical English word before checking.
NORMALISE = {
    "ups": "upi", "यूपीआय": "upi", "यूपीआई": "upi",
    "पिन": "pin", "pinn": "pin",
    "कलेक्ट": "collect", "collet": "collect",
    "रिफंड": "refund", "refand": "refund",
    "केवायसी": "kyc",
    "क्यूआर": "qr",
    "एनीडेस्क": "anydesk", "एनी डेस्क": "anydesk", "any desk": "anydesk",
    "ओटीपी": "otp", "ओ टी पी": "otp",
    "लिंक": "link",
    "अकाउंट": "account", "अकौंट": "account",
    "कॅशबॅक": "cashback", "कैशबैक": "cashback",
}

# Words that are risky on their own: never answer "safe" if these appear
HIGH_RISK = ["pin", "otp", "link", "qr", "cvv", "anydesk", "teamviewer",
             "screen share", "स्क्रीन शेअर", "refund", "cashback",
             # ENH-14: someone ELSE is asking the user to send money
             "पाठवायला सांग", "पाठवा म्हण", "भरायला सांग",
             "bhejne bol", "bhejne ko bol", "bhejo bol",
             "ask", "asking", "asked", "आस्क"]

# Rules are checked in order: (category, any of these words, AND one of these)
RULES = [
    ("REMOTE_APP", ["anydesk", "teamviewer", "quicksupport",
                    "screen share", "स्क्रीन शेअर"], None),
    ("COLLECT_REQUEST", ["collect"], None),
    ("REFUND_PIN", ["pin"], ["refund", "cashback", "receive", "मिळ",
                             "जमा", "lene ke liye", "paise lene"]),
    # ENH-12 / ENH-13: a link wrapped in a banking pretext = scam
    ("BANK_LINK", ["link"],
                  ["bank", "बँक", "बैंक", "account", "खाते", "खातं", "खाता",
                   "card", "कार्ड", "debit", "डेबिट", "credit", "credited",
                   "जमा", "रक्कम"]),                         
    ("KYC_OR_BILL_THREAT", ["kyc"], None),
    ("KYC_OR_BILL_THREAT", ["वीज", "लाईट बिल", "light bill", "electricity",
                            "बिजली", "bill", "बिल", "account", "खाते",
                            "card", "कार्ड", "debit", "डेबिट"],
                           ["कापणार", "कट", "cut", "band", "बंद", "block",
                            "ब्लॉक", "suspend"]),
    ("PRIZE_OR_JOB", ["lottery", "लॉटरी", "बक्षीस", "prize", "इनाम",
                      "jackpot", "जिंकलात", "winner"], None),
    ("PRIZE_OR_JOB", ["नोकरी", "job"], ["fee", "फी", "deposit", "डिपॉझिट",
                                         "पैसे भरा", "registration"]),
    # ENH-7 / ENH-8a: "you'll receive money" + "do something first" = scam
    ("PAY_TO_RECEIVE", ["refund", "cashback", "receive", "मिळ", "जमा", "milega", "paise lene"],
                       ["otp", "qr", "scan", "स्कॅन", "पैसे टाका", "पैसे भरा", "पैसे पाठवा",
                        "रुपये पाठवा", "रुपये भरा", "fee", "फी", "paise bhejo", "paise daalo"]),
    # ENH-8b: a link that promises a reward = scam
    ("LINK_REWARD", ["link"],
                    ["cashback", "refund", "prize", "बक्षीस", "offer", "ऑफर", "reward", "इनाम", "मिळ", "milega"]),
    # ENH-14: relative-in-trouble story + a request for money = scam
    ("FAMILY_EMERGENCY", ["accident", "ॲक्सिडेंट", "अॅक्सिडेंट", "अ‍ॅक्सिडेंट", "एक्सीडेंट",
                          "hospital", "हॉस्पिटल", "अस्पताल",
                          "police", "पोलीस", "पुलिस",
                          "अडकला", "अडकली", "phas gaya", "fas gaya",
                          "emergency", "इमर्जन्सी"],
                         ["पैसे पाठवा", "पैसे भरा", "पैसे टाका", "रुपये पाठवा", "पैसे हव",
                          "paise bhejne", "paise bhejo", "paise bhejna",
                          "paise chahiye", "paise daalo", "send money"]),
    ("KYC_OR_BILL_THREAT", ["otp"], ["share", "tell", "give", "send", "batao", "bata", "bhejo", "de do", "dedo",
                            "शेअर", "सांग", "द्या", "पाठव", "बताओ", "बता", "भेजो", "दे दो"]),                
]


@dataclass
class Result:
    category: str
    verdict: str
    matched: list = field(default_factory=list)
    language: str = "marathi"


def _ascii_word(word: str) -> str:
    """Regex for an English word that isn't part of a longer English word.
    Devanagari letters next to it are fine (e.g. 'refundसाठी' still matches)."""
    return rf"(?<![a-z]){re.escape(word)}(?![a-z])"


def normalise(text: str) -> str:
    text = text.lower()
    for variant, canonical in NORMALISE.items():
        if variant.isascii():
            text = re.sub(_ascii_word(variant), canonical, text)
        else:
            text = text.replace(variant, canonical)
    return text


def _find(text: str, words: list) -> list:
    """Return the words from the list that appear in the text."""
    found = []
    for w in words:
        hit = re.search(_ascii_word(w), text) if w.isascii() else (w in text)
        if hit:
            found.append(w)
    return found


# Words that are clearly Hindi vs clearly Marathi (both use Devanagari script)
HINDI_MARKERS = {"है", "हैं", "मुझे", "मैं", "क्या", "नहीं", "रहे", "रहा", "रही",
                 "आया", "आयी", "बताओ", "करूं", "करूँ", "हूं", "हूँ", "था", "थी",
                 "वाले", "बोला"}
MARATHI_MARKERS = {"आहे", "आहेत", "मला", "मी", "काय", "नाही", "आलाय", "आली",
                   "आला", "म्हणतायत", "म्हणाले", "करू", "टाका", "होईल", "असा", "आणि"}


def detect_language(text: str) -> str:
    """Roman script means Hinglish. In Devanagari, count Hindi vs Marathi
    marker words, because Hindi and Marathi share the same script."""
    # Skip । and ॥ (U+0964/0965) so "हूं।" is read as the word "हूं"
    words = re.findall(r"[\u0900-\u0963\u0966-\u097F]+", text)
    if not words:
        # BUG-19: no letters at all (silence, punctuation): use the default, Marathi
        if not re.search(r"[a-zA-Z]", text):
            return "marathi"
        return "hinglish"   # Roman script means Hinglish
    hindi = sum(1 for w in words if w in HINDI_MARKERS)
    marathi = sum(1 for w in words if w in MARATHI_MARKERS)
    return "hinglish" if hindi > marathi else "marathi"


def classify(text: str) -> Result:
    language = detect_language(text)
    clean = normalise(text.strip())

    # Empty or one-word input: ask the user to try again, give no verdict
    if len(clean.split()) < 2:
        return Result("RETRY", RETRY, [], language)

    for category, any_of, needs in RULES:
        hits = _find(clean, any_of)
        if not hits:
            continue
        extra = _find(clean, needs) if needs else []
        if needs and not extra:
            continue
        return Result(category, SCAM, hits + extra, language)

    # Safety first: risky words with no clear pattern are never "safe"
    risky = _find(clean, HIGH_RISK)
    if risky:
        return Result("UNCLEAR", SUSPICIOUS, risky, language)

    return Result("LIKELY_SAFE", LIKELY_SAFE, [], language)


if __name__ == "__main__":
    samples = [
        "मला मेसेज आलाय, रिफंडसाठी पिन टाका म्हणत आहे",
        "Ek collect request aaya hai 2000 ka, accept karu?",
        "लाईट बिल भरलं नाही तर आज रात्री वीज कापणार म्हणतायत",
        "Bank wale ne AnyDesk download karne bola",
        "मी भाजीवाल्याला 50 रुपये पाठवतोय",
        "UPS",
    ]
    for s in samples:
        r = classify(s)
        print(f"{r.verdict:12} {r.category:20} {r.language:9} {r.matched}")