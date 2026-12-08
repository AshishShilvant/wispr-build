"""Content for Jara Thamba: approved reply texts, reply audio, and demo samples."""
from pathlib import Path

BASE_DIR = Path(__file__).parent        # the folder this file lives in
AUDIO_DIR = BASE_DIR / "audio"          # Jara Thamba's approved replies
SAMPLES_DIR = BASE_DIR / "samples"      # example user messages

LANG_SUFFIX = {"marathi": "mr", "hinglish": "hi"}

# (category, language) -> reply text shown on screen.
# Matching audio file: audio/<category>_<mr|hi>.mp3
REPLIES = {
    ("REFUND_PIN", "marathi"):
        "जरा थांबा! पैसे मिळवण्यासाठी कधीच पिन टाकावा लागत नाही. "
        "हा मेसेज खोटा आहे, त्या लिंकवर अजिबात क्लिक करू नका.",
    ("COLLECT_REQUEST", "marathi"):
        "जरा थांबा! ही कलेक्ट रिक्वेस्ट आहे. ती स्वीकारलीत तर पैसे तुमच्या "
        "खात्यातून जातील. ओळखीची नसेल तर नाकारा.",
    ("KYC_OR_BILL_THREAT", "marathi"):
        "जरा थांबा! बँक किंवा वीज कंपनी कधीच फोनवर अशी घाई करत नाही. "
        "कोणालाही पैसे पाठवू नका आणि कोणतीही माहिती देऊ नका. अधिकृत नंबरवरच विचारा.",
    ("REMOTE_APP", "marathi"):
        "जरा थांबा! कोणतंही ॲप डाउनलोड करू नका आणि स्क्रीन शेअर करू नका. "
        "बँक कधीच असं सांगत नाही.",
    ("PRIZE_OR_JOB", "marathi"):
        "जरा थांबा! बक्षीस किंवा नोकरीसाठी आधी पैसे मागणारे फसवे असतात. "
        "कोणतेही पैसे भरू नका.",
    ("UNCLEAR", "marathi"):
        "मला नक्की खात्री नाही. म्हणून सध्या पैसे पाठवू नका आणि पिन टाकू नका. "
        "आधी घरातल्या कोणाला तरी विचारा.",
    ("LIKELY_SAFE", "marathi"):
        "यात फसवणुकीची लक्षणं दिसत नाहीत. तरीही पिन फक्त तुम्ही स्वतः "
        "पैसे पाठवतानाच टाका.",
    ("PAY_TO_RECEIVE", "marathi"): "जरा थांबा! पैसे मिळवण्यासाठी कधीच ओटीपी सांगावा लागत नाही, क्यूआर स्कॅन करावा लागत नाही, किंवा आधी पैसे भरावे लागत नाहीत. ही फसवणूक आहे.",
    ("LINK_REWARD", "marathi"): "जरा थांबा! कॅशबॅक, रिफंड किंवा बक्षीसाच्या नावाने आलेल्या लिंकवर अजिबात क्लिक करू नका. अशा लिंक पैसे चोरण्यासाठीच पाठवल्या जातात.",
    ("COLLECT_REQUEST", "hinglish"):
        "Zara ruko! Ye collect request hai. Accept karoge to paise aapke "
        "account se jaayenge. Jaan-pehchaan ka nahi hai to decline karo.",
    ("REMOTE_APP", "hinglish"):
        "Zara ruko! Koi bhi app download mat karo aur screen share mat karo. "
        "Bank kabhi aisa nahi kehta.",
    ("UNCLEAR", "hinglish"):
        "Mujhe pakka nahi pata. Isliye abhi paise mat bhejo aur PIN mat daalo. "
        "Pehle ghar mein kisi se pucho.",
        # ENH-12 / ENH-13: link wrapped in a banking pretext
    ("BANK_LINK", "marathi"):
        "जरा थांबा! बँक कधीच पैसे तपासायला, खातं चालू ठेवायला किंवा कार्ड बंद करायला लिंक पाठवत नाही. "
        "त्या लिंकवर अजिबात क्लिक करू नका. कार्डच्या मागच्या नंबरवर फोन करा किंवा बँकेत स्वतः जाऊन विचारा.",
    ("BANK_LINK", "hinglish"):
        "Zara ruko! Bank kabhi paise check karne, account chalu rakhne ya card band karne ke liye link nahi bhejta. "
        "Us link par bilkul click mat karo. Card ke peeche wale number par call karo ya khud bank jaakar pucho.",
    # ENH-14: family-emergency scam
    ("FAMILY_EMERGENCY", "marathi"):
        "जरा थांबा! घरच्यांचा अपघात किंवा अडचण सांगून पैसे मागणं ही नेहमीची फसवणूक आहे. "
        "पैसे पाठवण्याआधी त्या व्यक्तीला स्वतः त्यांच्या नेहमीच्या नंबरवर फोन करून खात्री करा.",
    ("FAMILY_EMERGENCY", "hinglish"):
        "Zara ruko! Ghar walon ke accident ya musibat ka bahana bana kar paise maangna aam fraud hai. "
        "Paise bhejne se pehle khud unke apne number par call karke confirm karo.",
    ("RETRY", "marathi"):
        "आवाज नीट ऐकू आला नाही, किंवा माहिती अपुरी आहे. "
        "तुम्हाला आलेला मेसेज किंवा फोन कॉल पुन्हा थोडक्यात सांगा.",
    # Hinglish versions of the remaining categories (so Hindi speakers never get Marathi)
    ("REFUND_PIN", "hinglish"):
        "Zara ruko! Paise lene ke liye kabhi PIN nahi daalna padta. "
        "Ye message nakli hai, us link par bilkul click mat kijiye.",
    ("KYC_OR_BILL_THREAT", "hinglish"):
        "Zara ruko! Bank ya bijli company kabhi phone par aisi jaldbaazi nahi karti. "
        "Kisi ko paise mat bhejiye aur koi jaankari mat dijiye. Sirf official number par hi puchhiye.",
    ("PRIZE_OR_JOB", "hinglish"):
        "Zara ruko! Inaam ya naukri ke liye pehle paise maangne wale log fraud hote hain. "
        "Unhe bilkul paise mat dijiye.",
    ("PAY_TO_RECEIVE", "hinglish"):
        "Zara ruko! Paise lene ke liye na toh OTP batana padta hai, na QR scan karna padta hai, aur na hi pehle paise dene padte hain. "
        "Ye fraud hai.",
    ("LINK_REWARD", "hinglish"):
        "Zara ruko! Cashback, refund ya inaam ke naam par aaye link par bilkul click mat kijiye. "
        "Aise link paise churane ke liye hi bheje jaate hain.",
    ("LIKELY_SAFE", "hinglish"):
        "Isme fraud jaisa kuch nahi lag raha hai. "
        "Phir bhi, PIN sirf tabhi daaliye jab aap khud kisi ko paise bhej rahe hon.",
    ("RETRY", "hinglish"):
        "Awaaz theek se sunai nahi di, ya jaankari adhoori hai. "
        "Aapko jo message ya phone call aaya hai, woh phir se short mein bataiye.",    
}


def get_reply(category: str, language: str):
    """Return (reply_text, audio_path or None).
    If there's no Hinglish version yet, fall back to Marathi."""
    if (category, language) not in REPLIES:
        language = "marathi"
    text = REPLIES[(category, language)]
    audio = AUDIO_DIR / f"{category.lower()}_{LANG_SUFFIX[language]}.mp3"
    return text, (audio if audio.exists() else None)


# Demo samples: the input clip (samples/) and what the person said
SAMPLES = [
    {"label": "📩 Refund message asks for PIN",
     "file": "01_refund_pin_mr.mp3",
     "transcript": "मला… एक मेसेज आलाय. रिफंडसाठी पिन टाका म्हणतायत. मी पिन टाकू का?"},
    {"label": "💰 Refund: pay money first",
     "file": "07_refund_pay_mr.mp3",
     "transcript": "मला… रिफंडचा मेसेज आलाय. रिफंड मिळवण्यासाठी आधी थोडे पैसे भरा म्हणतायत. भरू का?"},
    {"label": "🔗 Link promises cashback",
     "file": "08_link_cashback_mr.mp3",
     "transcript": "मला… एक लिंक आलीय. त्यावर क्लिक केलं तर पाचशे रुपये कॅशबॅक मिळेल म्हणतायत. क्लिक करू का?"},
    {"label": "🚑 Son's accident, send money",
     "file": "09_family_emergency_mr.mp3",
     "transcript": "मला… मेसेज आलाय, माझ्या मुलाचा ॲक्सिडेंट झालाय. लगेच पैसे पाठवा म्हणतायत. पाठवू का?"},
    {"label": "🏦 Bank: money credited, click link",
     "file": "10_bank_link_mr.mp3",
     "transcript": "मला बँकेचा मेसेज आलाय, खात्यात पैसे जमा झालेत. चेक करायला लिंकवर क्लिक करा म्हणतायत. करू का?"},   
    {"label": "📞 Electricity will be cut tonight",
     "file": "02_bill_threat_mr.mp3",
     "transcript": "फोन आला होता… लाईट बिल भरलं नाही तर आज रात्री वीज कापणार "
                   "म्हणतायत. मी आत्ताच पैसे भरू का?"},
    {"label": "🎁 Lottery prize, pay a fee first",
     "file": "03_prize_mr.mp3",
     "transcript": "मला… लॉटरी लागली असा मेसेज आलाय. बक्षीस घेण्यासाठी आधी पाचशे "
                   "रुपये भरा म्हणतायत. हे खरं आहे की खोटं?"},
    {"label": "💸 Collect request (Hinglish)",
     "file": "05_collect_request_hi.mp3",
     "transcript": "Ek collect request aaya hai… do hazaar ka. Accept karu… ya nahi?"},
    {"label": "🖥️ Bank says install AnyDesk (Hinglish)",
     "file": "06_remote_app_hi.mp3",
     "transcript": "Bank wale ka phone aaya tha… AnyDesk download karne bola. Kya karu?"},
    {"label": "🥬 Paying the vegetable seller",
     "file": "04_safe_mr.mp3",
     "transcript": "मी भाजीवाल्याला पन्नास रुपये पाठवतोय. बरोबर आहे ना?"}, 
]