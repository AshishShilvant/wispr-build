# ✋ जरा थांबा (Jara Thamba): Voice Check Before You Pay

**A Marathi-first voice assistant that tells elderly and first-time UPI users whether a message or call is a scam *before* they pay.**

You describe the suspicious message or call out loud, in Marathi or Hinglish. Jara Thamba says, in a calm voice, whether it's a scam and exactly what to do next.

**New at the finale (13 Dec):** it also works on **WhatsApp**: send a voice note, get the verdict and the same spoken reply back. See [WhatsApp channel](#whatsapp-channel-built-at-the-finale).

Built solo for the **Scaler × Wispr "India Runs on Voice" Hackathon 2026**, theme: *Everyday access for all*.

---

## Quick start (no keys needed)

```bash
git clone https://github.com/AshishShilvant/wispr-build.git
cd wispr-build
docker compose up --build
```

Open **http://localhost:8501**.

The app starts in **demo mode** with no API key. Click any **"Try a sample"** button:
1. The sample plays automatically: a user describing a suspicious message.
2. Jara Thamba's verdict and reply text appear straight away.
3. **Click ▶ on the reply player to hear the spoken reply.** In demo mode the reply doesn't auto-play, so it can't talk over the sample.

With a Sarvam key (live voice mode), you record your own message and the spoken reply **plays automatically** as soon as the verdict appears.

### Environment variables

| Variable | Required? | What it does |
|---|---|---|
| `SARVAM_API_KEY` | **No** (optional) | Turns on live voice recording (Sarvam AI speech-to-text). Without it the app runs in demo mode, and the mic section shows *"Voice recording: key not set."* |
| `WAAPI_TOKEN`, `WAAPI_INSTANCE_ID` | Only for the WhatsApp bot | WaAPI token and instance ID for the linked WhatsApp number. The web app never reads them. |

To try live voice: copy `.env.example` to `.env`, paste your key from [dashboard.sarvam.ai](https://dashboard.sarvam.ai) and restart. Docker Compose passes the key into the container automatically. The key is never baked into the image (`.dockerignore` excludes `.env`).

### Run without Docker

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

---

## Why this exists

My parents are in their 60s and use UPI every day, just like many older and first-time UPI users across Maharashtra who think and speak in Marathi. People like them regularly get calls or messages saying, "Enter your PIN to get a refund," "Your electricity will be cut tonight," or "Click this link for cashback." Because they cannot easily tell what is real and the family member they would normally ask is not always around, they are the ones who get hurt the most.

The scale of this problem is massive and happening daily. According to a Rajya Sabha reply, UPI frauds in FY26 up to 15 March 2026 reached 16.29 lakh incidents worth ₹1,226.37 crore, the highest year ever. Close to home, Maharashtra Cyber logged 2,08,767 complaints and ₹2,119.69 crore of reported cyber fraud between January and August 2026. In Pune city alone, there were 536 cyber financial fraud cases worth around ₹200 crore between January and May 2026. Scam waves hit thousands of people at once, leaving families to repeatedly check messages for their parents.

Why now and why voice? Because the scam reaches elderly users through phone calls and voice, yet almost every tool to verify it is typing-first and in English. Speaking in Marathi is how they naturally ask for help, and Indian-language voice AI is finally accurate enough to understand regional speech.

Their alternatives fall short: calling a son or daughter who may be busy at work, dialing the 1930 helpline, which only helps after the money is already gone, or reading text-heavy English warnings inside bank apps. Jara Thamba sits right in that critical gap before they pay.

**The key design decision:** Jara Thamba checks *before* you act, not during the call. You can't use the mic while you're on a scam call, and the moment of risk is when you're about to pay, enter a PIN or click a link.

---

## What it does

### Two modes, one checker

| | **Mode 1: demo (no key)** | **Mode 2: live voice (key set)** |
|---|---|---|
| Input | 10 pre-recorded sample descriptions | Your voice, through the browser mic |
| Speech-to-text | Not needed (transcripts are built in) | Sarvam AI `saaras:v4`, Marathi (`mr-IN`) |
| Scam check | **Offline rule-based checker** (same code in both modes) | Same |
| Reply | Pre-recorded spoken reply + text | Same, auto-plays |

The checker is fully offline: no LLM, no network call. It gives the same answer every time, it's free to run, and it keeps working if any voice provider goes down.

### Scam patterns it flags

| Verdict | Category | Example (what the user might say) | Sample button |
|---|---|---|---|
| 🛑 Scam | `REFUND_PIN`: PIN asked for to "receive" money | रिफंडसाठी पिन टाका म्हणतायत | 📩 Refund message asks for PIN |
| 🛑 Scam | `PAY_TO_RECEIVE`: pay, share an OTP or scan a QR to "receive" a refund or cashback | रिफंड मिळवण्यासाठी आधी पैसे भरा / दहा रुपये पाठवा / ओटीपी सांगा | 💰 Refund: pay money first |
| 🛑 Scam | `LINK_REWARD`: a link that promises cashback, a refund or a prize | लिंकवर क्लिक केलं तर कॅशबॅक मिळेल | 🔗 Link promises cashback |
| 🛑 Scam | `FAMILY_EMERGENCY`: a relative-in-trouble story (accident, hospital, police) and someone asking you to send money | मुलाचा ॲक्सिडेंट झालाय, लगेच पैसे पाठवा म्हणतायत | 🚑 Son's accident, send money |
| 🛑 Scam | `BANK_LINK`: a link wrapped in a banking excuse (money credited, account check, card closing) | खात्यात पैसे जमा झालेत, चेक करायला लिंकवर क्लिक करा | 🏦 Bank: money credited, click link |
| 🛑 Scam | `KYC_OR_BILL_THREAT`: KYC, bank account, card or electricity cut-off threats, or anyone asking you to **share, tell or send an OTP** (English, Marathi or Hindi) | आज रात्री वीज कापणार / डेबिट कार्ड बंद होईल / *The bank asked me to share my OTP* | 📞 Electricity will be cut tonight |
| 🛑 Scam | `PRIZE_OR_JOB`: lottery, prize or job that needs a fee first | लॉटरी लागली, आधी पाचशे रुपये भरा | 🎁 Lottery prize, pay a fee first |
| 🛑 Scam | `COLLECT_REQUEST`: a UPI collect request from a stranger | Ek collect request aaya hai… accept karu? | 💸 Collect request (Hinglish) |
| 🛑 Scam | `REMOTE_APP`: AnyDesk, TeamViewer or screen share | Bank wale ne AnyDesk download karne bola | 🖥️ Bank says install AnyDesk (Hinglish) |
| ⚠️ Be careful | `UNCLEAR`: a risky word (PIN, OTP, QR, link, refund) or someone else asking you to send money, with no clear scam story | मला एक ओटीपी आला आहे / पैसे पाठवायला सांगत आहेत | No sample: live voice only |
| ✅ No scam signs | `LIKELY_SAFE`: an ordinary payment you are making yourself | मी भाजीवाल्याला पन्नास रुपये पाठवतोय | 🥬 Paying the vegetable seller |
| 🎙️ Try again | `RETRY`: silence or too little to judge | (silence) / हॅलो | No sample: live voice only |

**After every 🛑 result**, the app also shows the national cyber-fraud helpline **📞 1930** and a link to **cybercrime.gov.in**, with one line in Marathi or Hinglish: *if money has already left your account, call 1930 right away*.

**Safety-first by design:** when in doubt, the checker says *"be careful"*, never *"safe"*. A false alarm costs a phone call to family; a false "safe" costs someone's savings.

### Languages

- **Marathi first**: every category has a Marathi reply.
- **Hinglish for every category**: language is detected from marker words (है/मुझे/क्या vs आहे/मला/काय), so Hindi spoken in Devanagari gets a Hinglish reply and Hinglish audio for every verdict.
- **Marathi by default**: when there's no evidence of the language (silence, or a single word with no marker), the reply is in Marathi.

---

## How it's built

| Part | Choice |
|---|---|
| UI | Python + Streamlit |
| Speech-to-text | Sarvam AI `saaras:v4` (Mode 2 only) |
| Scam detection | Offline rule engine (`checker.py`): normalisation of Devanagari, Roman and misheard spellings → ordered rules → safety-first fallback |
| Spoken replies | Sarvam Bulbul v4 voice (`shubh_enhi_ads`, 0.95× pace), **pre-recorded and human-reviewed**, so every reply is exactly what we approved |
| Packaging | Docker + Docker Compose; starts with no key |
| WhatsApp channel | `wa_bot.py` + `waapi.py` (WaAPI, standard library only): same checker and replies |
| Tests | Pytest, 116 tests |

```
app.py              UI: samples, mic, verdict box, audio
checker.py          offline scam rules, normalisation, language detection
content.py          reply texts, audio lookup (Hinglish → Marathi fallback), sample list
audio/              17 spoken replies (Jara Thamba's voice)
samples/            10 sample user descriptions (a different voice)
tests/              Pytest suite
wa_bot.py           WhatsApp bot: voice note in -> Sarvam -> checker -> text + spoken reply out
waapi.py            tiny WaAPI client (standard library only)
.streamlit/         config: usage statistics off, minimal toolbar
```

---

## WhatsApp channel (built at the finale)

A mentor asked on finale day: *why not WhatsApp? Seniors already use it.* So it was built during the sprint.

**Flow:** someone sends a voice note (or a text) to the Jara Thamba WhatsApp number → `wa_bot.py` picks it up → Sarvam speech-to-text (the same call as the app; WhatsApp's OGG audio works directly) → the **same offline checker** → a text reply with the verdict, what was heard, the approved reply and 1930 for scams → the **same pre-recorded spoken reply** as an audio file.

```bash
# .env needs SARVAM_API_KEY, WAAPI_TOKEN and WAAPI_INSTANCE_ID
python wa_bot.py      # polls every 3 s; Ctrl+C to stop
```

- **Polling, not webhooks**, so it runs from a laptop with no public URL or tunnel.
- Ignores old messages and groups; if WaAPI or Sarvam fails, it logs the error and keeps running.
- **Tested** from two phones: the first version sent the spoken reply as a voice note, which played on WhatsApp desktop but **would not download on phones**, so it now goes as an audio file, which downloads and plays on both.
- **Status:** the WaAPI demo number was disconnected after the finale demo video was recorded (15 Dec). The code stays in the repo; running it again needs a WaAPI instance and the environment variables above.

---

## Testing and quality

I'm a QA engineer by profession, so testing drove this build rather than coming at the end.

### Run the tests yourself

```bash
docker compose run --rm jara-thamba pytest -v     # inside the container (Linux)
pytest -v                                          # or locally
```

**116 tests, all passing** (102 before the finale, 9 added test-first on finale day, and 5 more from gaps found after it):

| Test group | What it proves |
|---|---|
| Demo samples (10) | Every sample button gives the right category, verdict and language |
| Scam rules | Each scam pattern, including the ones found during exploratory testing |
| **Real users' own words** | The exact speech-to-text transcripts from real voice notes (a family member's, and my own) are caught: money-credited links, card-closure links, and the "son had an accident, send money" scam |
| **Guard rails** | Ordinary payments, *"मला रिफंड मिळाला"* (I got my refund), a bank statement with no link, and a family member sharing a YouTube link are **not** flagged as scams |
| Risky words alone | "मला एक ओटीपी आला आहे" stays amber, not red; someone else asking you to send money is never green, in English too (*"my friend is asking me for ₹5,000"*) |
| **OTP share requests** | *"share my OTP"*, *"ओटीपी सांगा"*, *"OTP batao"* and the spaced *"ओ टी पी"* that speech-to-text writes for English speech are red; just receiving an OTP stays amber |
| Language detection | Marathi vs Hindi in Devanagari vs Roman Hinglish; the Hindi full stop (।) and silence |
| Retry | Empty, blank and one-word input asks the user to try again |
| Content integrity (48) | Every scam rule has a reply in **both** languages, each language gets its own reply, and every reply and every sample has its audio file, so a missing clip fails the build, not the demo |

![Pytest inside Docker](docs/test-evidence/pytest-in-docker.png)

*Two excerpts of `pytest -v` inside Docker (the dashed line marks the gap): the real-user cases (U2, U3, U5, U6) and their guard rails, the BUG-18 and BUG-19 tests, and the check that every category has its own Marathi and Hinglish reply, ending in 102 passed (taken before the finale; the suite is now 116). U-numbers match the test log.*

### How I tested

1. **Exploratory testing by voice**: 14 real spoken cases in Marathi and Hinglish through the live mic (test log: Session 1).
2. **Test-first bug fixing**: every bug got a failing Pytest test *before* the fix (red → green).
3. **Three-layer regression**: automated suite → live mic (Mode 2) → no-key demo (Mode 1), then again inside Docker.
4. **Real users**: my parents (60+) listened to the replies and picked the speaking pace (0.95×). A family member sent WhatsApp voice notes describing real scam messages in their own words; I played them into the live mic. Their exact transcripts became the failing tests for ENH-12 and ENH-13.
5. **Failure testing**: switched Wi-Fi off mid-demo to check that live voice fails gracefully and the offline samples keep working.
6. **Secret hygiene**: verified the API key was never committed, in any file or any past commit, before making the repo public.

### Bugs found and fixed

| ID | What testing found | Fix |
|---|---|---|
| BUG-1 | "रिफंडसाठी **पैसे** टाका" was marked **safe** (found when I said पैसे instead of पिन by accident) | Refund and cashback treated as high-risk |
| BUG-3 | "बँक **अकाउंट** ब्लॉक होईल" marked **safe**: the speech-to-text wrote "account" in Devanagari | Normalise Devanagari spellings |
| BUG-4 | Hindi spoken in Devanagari was detected as Marathi | Marker-word language detection |
| ENH-5 | Silence or "हॅलो" got a scam-style verdict | New "please try again" verdict |
| ISSUE-6 | A KYC call got a reply about the electricity company | Generic bank/bill reply |
| ENH-7 / 8 | Refund-pay-first, OTP/QR-to-receive and link-for-cashback only got *"be careful"* | New `PAY_TO_RECEIVE` and `LINK_REWARD` rules + replies |
| ENH-10 | "आधी **दहा रुपये** पाठवा" (scammer names a small amount) slipped through | Added "रुपये पाठवा / रुपये भरा" |
| ENH-11 | The two most common scams had no sample, so they were invisible in demo mode | Two new sample buttons, scams listed first |
| ENH-12 | Real user: "money has been credited to your account, click the link to check" (Marathi and Hindi) only got *"be careful"* | New `BANK_LINK` rule: a link + any bank, account, card or credited word |
| ENH-13 | Real user: "you asked to close your debit card; if not, click the link" only got *"be careful"* | Card words added to the account-threat rule; covered by `BANK_LINK` |
| ENH-14 | **"My son had an accident, they're asking me to send money" was marked safe** | New `FAMILY_EMERGENCY` rule; anyone else asking you to send money is never green |
| ENH-15 | Risk review for the live demo: if the network or the speech-to-text service failed, the app crashed with an error screen | Calm Marathi + English "voice service unavailable, try a sample" message; tested by switching Wi-Fi off and on |
| ENH-16 | A scam warning didn't say what to do if money was already lost | 1930 helpline badge + cybercrime.gov.in link on every 🛑 result |
| ENH-17 | Hindi speakers got Marathi replies for 7 of 12 categories | Hinglish reply text and audio for every category; a guard test fails if any category is missing one |
| BUG-18 | "…पैसे दे रहा हूं**।**" got a Marathi reply: the Hindi full stop stuck to the last word, so "हूं" wasn't counted as Hindi | Ignore । and ॥ when reading words |
| BUG-19 | Found while checking ENH-17's side effects: silence was read as Hinglish, so a Marathi user who said nothing would now hear the Hindi retry | No letters at all means the default, Marathi |
| ENH-23 | **Finale day, live test on venue Wi-Fi:** *"The bank asked me to share my OTP to unblock the account"* only got *"be careful"* | New rule: OTP + share/tell/give/send words (English, Marathi, Hindi) is a scam; placed last so more specific rules still win |
| BUG-24 | Found while re-testing ENH-23: speech-to-text sometimes writes English speech in Devanagari, as *"ओ टी पी"* with spaces, and "share my OTP" then showed **no scam signs** | Normalise the spaced form to `otp`; guard test keeps *"मला एक ओ टी पी आला आहे"* amber |
| BUG-25 | **Found by my evaluator at the finale**, trying to trick it: *"my friend Ashish is asking me for ₹5,000 because he lost his card"*, spoken in English, showed **no scam signs** (the "someone else asks for money" signal only knew Marathi and Hindi phrasing) | English *ask / asking / asked* (and *आस्क…*, as speech-to-text writes it) count as a risky signal, so it's amber, never green; his exact sentence is a test case |
| BUG-26 | **Found while recording the demo video:** the same family-emergency message went 🛑 on one take and ⚠️ on the next. Speech-to-text wrote "accident" as *ॲक्सिडेंट* the first time and *अॅक्सिडेंट* (अ + ॅ, two characters that look identical) the second | Both spellings in the family-emergency rule; the second take's exact transcript is a test case |

*IDs come from one shared counter in the order things were found, as in Jira, and they match the test log and the commit messages. #2 and #20 aren't bugs in the scam check; they're listed under Known limitations below. #9 was fixed by BUG-19.*

**The most important one wasn't a code bug.** During regression, the refund-pay-first and link-for-cashback cases *passed against the spec* (amber, "be careful"). I challenged the spec itself: a scam checker that only says "be careful" to the most common UPI scams fails its purpose. The spec changed, the tests changed first, then the code.

**The finale-day fix shows the process under pressure.** A live English test at the venue found ENH-23; the re-test found BUG-24, which was worse (green, not amber) and only appeared because the first live run went red for a different reason (*"अनब्लॉक"* contains *"ब्लॉक"*). Failing tests first, then two small fixes, all merged within an hour.

**After the finale, two more.** BUG-25 came from the evaluator's own attempt to trick the app; BUG-26 from the same sentence giving two different verdicts on two takes, which pointed straight at the speech-to-text output rather than the checker. Same process both times: exact transcript as a failing test, smallest fix, full suite green.

**The most serious one came from real use.** After submission, I tested the common relative-in-trouble scam myself through the live mic: *"my son had an accident, they're asking me to send money."* The app said *"no scam signs"*. The missing signal was simple: green should only be possible when **you** start the payment, never when **someone else** asks for money. That became a failing test first, then the `FAMILY_EMERGENCY` rule.

### Known limitations (honest list)

- **Pattern-based, not AI.** It recognises the 9 scam patterns above. If a message contains a risky word it doesn't recognise (PIN, OTP, QR, link, refund…), or someone else is asking you to send money, it answers *"be careful"*, not *"safe"*. A brand-new scam story that uses **none** of these words (for example, "your parcel is stuck at customs, pay the duty") can still show *"no scam signs"*. Even then, the reply reminds the user to enter a PIN only when they are sending money themselves. Closing this gap is the first roadmap item.
- **"मी माझा पिन कोणालाही सांगत नाही"** (I never share my PIN) shows amber. That's a deliberate trade-off: handling negation risks marking real scams as safe.
- **ISSUE-2:** if two recordings in a row give the identical reply, Streamlit doesn't auto-replay the second one (the verdict still shows). This is a prototype quirk.
- **ISSUE-20:** live voice uses Marathi speech-to-text (`mr-IN`), so Hindi speech is sometimes written down as Marathi words ("click karu kya?" became "क्लिक कराल का?"). The scam is still caught, but the reply comes in Marathi. Switching to automatic language detection is on the roadmap; I didn't change it before the finale because Marathi accuracy matters most.
- The live mic needs a Sarvam key; demo mode covers every scam category without one.
- **OTP requests reuse the bank-threat reply** ("a bank never rushes you like this… don't share any information"). A dedicated *"a bank never asks for your OTP"* reply is next.
- **A bank's own warning, *"never share your OTP"*, shows red.** Deliberate: like the PIN case above, it over-warns rather than risk under-warning.
- **WhatsApp channel is a prototype**: it runs on WaAPI, an unofficial WhatsApp API, on a separate number, and the spoken reply arrives as an audio file rather than a green voice-note bubble (voice-note format needs an audio conversion). A bank pilot would use the official WhatsApp Business API.

---

## Built with voice

I built this project with Wispr Flow: I dictated my requirements and prompts to my AI assistant, and wrote this README and the pitch deck out loud. In English, dictation was fast, smooth and accurate for prompts and documentation.

Marathi was a different story. When I spoke Marathi, "पिन टाकू का" came out as "Pintakoka", and "UPI" was heard as "UPS". That gap matters for this product: the people Jara Thamba is built for speak Marathi, so live voice mode uses Sarvam AI's Indian-language speech-to-text. In my testing it transcribed Marathi accurately enough for the checker, and when it misheard a word ("आलाय" as "जाळाय"), the scam was still caught.

---

## Privacy

- **Demo mode sends nothing anywhere**: the checker runs locally.
- **Live mode** sends the recording to Sarvam AI for speech-to-text only. The scam check itself still runs locally.
- **WhatsApp bot**: voice notes travel through WhatsApp and WaAPI, then to Sarvam for speech-to-text; the bot keeps nothing on disk.
- No accounts, no storage of recordings or transcripts, and Streamlit usage statistics are switched off.

---

## Roadmap (not built yet)

- **WhatsApp at scale**: move the finale prototype to the official WhatsApp Business API with a bank, and send replies as true voice notes.
- **Dedicated OTP reply** ("a bank never asks for your OTP"), and replies that follow the spoken language rather than the transcript's script.
- **Phone helpline** (IVR) for users without smartphones.
- **AI classifier** for unseen scam phrasing (new stories with none of the words the rules know), with this offline checker kept as the fallback.
- More Indian languages, and automatic language detection in speech-to-text (fixes ISSUE-20).
- Pilots with senior-citizen associations in Pune, then bank branches.

---

*Built by Ashish Shilvant: QA and test automation (14+ years, BFSI/payments).*
