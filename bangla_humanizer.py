"""Detect AI-sounding Bangla, Roman Bangla, Hindi, and Urdu prose.

bangla-humanizer is a dependency-free checker for Bangla writing.
It does not rewrite text by itself; it finds the patterns that make
Bangla prose sound machine-written or translated, scores them, and
tells the writer (or an AI editor following SKILL.md) what to change.

>>> report = analyze("বর্তমান যুগে প্রযুক্তি গুরুত্বপূর্ণ ভূমিকা পালন করে।")
>>> report.score > 0
True
>>> report.findings[0].pattern
'stock-phrase'
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

__all__ = ["Finding", "Report", "analyze", "main"]
__version__ = "0.3.0"

STOCK_PHRASES = [
    "বর্তমান যুগে", "আজকের এই আধুনিক বিশ্বে", "নিঃসন্দেহে বলা যায়",
    "গুরুত্বপূর্ণ ভূমিকা পালন করে", "উল্লেখযোগ্য হারে", "পরিশেষে বলা যায়",
    "একটি উল্লেখযোগ্য অর্জন", "সর্বোপরি", "উল্লেখ্য যে", "বলা বাহুল্য",
    "দিন দিন বৃদ্ধি পাচ্ছে", "অপরিহার্য হয়ে উঠেছে", "যুগান্তকারী",
    "বৈপ্লবিক পরিবর্তন", "নতুন দিগন্ত", "অসামান্য অবদান",
]

CHATBOT_RESIDUE = [
    "অবশ্যই!", "নিশ্চয়ই!", "এখানে একটি", "দেওয়া হলো:",
    "আশা করি এটি আপনার", "আশা করি ভালো লেগেছে", "আরো কিছু জানতে চাইলে",
    "আরও কিছু জানতে চাইলে", "জানাতে দ্বিধা করবেন না", "খুশি হলাম সাহায্য করতে পেরে",
]

OVER_FORMAL = {
    "হেতু": "কারণ", "ব্যবহারপূর্বক": "ব্যবহার করে", "কিন্তু পরন্তু": "তবে",
    "প্রারম্ভ": "শুরু", "সমাপ্তি": "শেষ", "অতঃপর": "তারপর",
    "তদুপরি": "তার উপর", "ইতিমধ্যে": "এরই মধ্যে", "যথেষ্ট পরিমাণে": "যথেষ্ট",
}

SADHU_FORMS = ["করিয়া", "হইয়াছে", "হইয়াছিল", "থাকিবে", "করিবে", "যাইবে",
               "হইবে", "করিতেছে", "বলিয়াছে", "দিয়াছে", "নিয়াছে", "গিয়াছে"]
CHOLITO_FORMS = ["করে", "হয়েছে", "থাকবে", "করবে", "যাবে", "হবে", "করছে", "বলেছে"]

PASSIVE_MARKERS = ["গৃহীত হয়েছে", "করা হয়েছে", "দেওয়া হয়েছে", "নেওয়া হয়েছে",
                   "ব্যবহৃত হতে পারে", "পরিচালিত হয়", "সম্পন্ন হয়েছে"]

PRONOUNS = {"আপনি": "আপনি", "আপনার": "আপনি", "তুমি": "তুমি", "তোমার": "তুমি",
            "তুই": "তুই", "তোর": "তুই"}

# Hindi (Devanagari) patterns
HINDI_STOCK = [
    "आज के आधुनिक युग में", "वर्तमान समय में", "निःसंदेह कहा जा सकता है",
    "महत्वपूर्ण भूमिका निभाता है", "महत्वपूर्ण भूमिका निभाती है", "उल्लेखनीय है कि",
    "अंत में कहा जा सकता है", "कुल मिलाकर", "दिन-ब-दिन बढ़ता जा रहा है",
    "क्रांतिकारी बदलाव", "नया आयाम", "अभूतपूर्व",
]
HINDI_CHATBOT = [
    "बिल्कुल!", "ज़रूर!", "यहाँ एक", "प्रस्तुत है:", "आशा है कि यह आपके",
    "आशा है आपको पसंद आया", "और कुछ जानना चाहें तो", "मदद करके खुशी हुई",
]
HINDI_OVER_FORMAL = {
    "अतएव": "इसलिए", "परंतु": "लेकिन", "प्रारंभ": "शुरुआत",
    "समाप्ति": "अंत", "द्वारा किया गया": "ने किया", "हेतु": "के लिए",
}
HINDI_PRONOUNS = {"आप": "आप", "आपका": "आप", "तुम": "तुम", "तुम्हारा": "तुम",
                  "तू": "तू", "तेरा": "तू"}

# Urdu (Nastaliq) patterns
URDU_STOCK = [
    "موجودہ دور میں", "آج کے جدید دور میں", "بلاشبہ کہا جا سکتا ہے",
    "اہم کردار ادا کرتا ہے", "اہم کردار ادا کرتی ہے", "قابل ذکر ہے کہ",
    "آخر میں کہا جا سکتا ہے", "مجموعی طور پر", "دن بدن بڑھتا جا رہا ہے",
    "انقلابی تبدیلی", "نئی جہت", "بے مثال",
]
URDU_CHATBOT = [
    "بالکل!", "ضرور!", "یہاں ایک", "پیش ہے:", "امید ہے کہ یہ آپ کے",
    "امید ہے آپ کو پسند آیا", "مزید کچھ جاننا چاہیں تو", "مدد کر کے خوشی ہوئی",
]
URDU_OVER_FORMAL = {
    "لہٰذا": "اس لیے", "تاہم": "لیکن", "آغاز": "شروع",
    "اختتام": "آخر", "بذریعہ": "سے", "وجہ سے": "کی وجہ سے",
}
URDU_PRONOUNS = {"آپ": "آپ", "آپ کا": "آپ", "تم": "تم", "تمہارا": "تم",
                 "تو": "تو", "تیرا": "تو"}

# Roman Bangla (Banglish) patterns — how millions actually type Bangla.
# Matched case-insensitively; common spelling variants are listed too,
# because Banglish has no single standard spelling.
ROMAN_STOCK = [
    "bortoman juge", "ajker ei adhunik biswe", "nisshondehe bola jay",
    "guruttopurno bhumika palon kore", "ullekhjoggo hare",
    "ullakhjogyo hare", "porisheshe bola jay", "sorbopori",
    "ullekhho je", "bola bahullo", "din din briddhi pacche",
    "din din briddhi pachche", "oporiharjo hoye utheche", "jugantokari",
    "boiprobik poriborton", "notun digonto", "oshamanno obodan",
]
ROMAN_CHATBOT = [
    "obossoi!", "oboshshoi!", "obosshoi!", "nishchoi!", "ekhane ekti",
    "dewa holo:", "asha kori eti apnar", "asha kori bhalo legeche",
    "aro kichu jante chaile", "janate didha korben na",
    "khushi holam sahajjo korte pere",
]
ROMAN_PRONOUNS = {"apni": "apni", "apnar": "apni", "tumi": "tumi",
                  "tomar": "tumi", "tui": "tui", "tor": "tui"}


@dataclass
class Finding:
    pattern: str
    match: str
    advice: str
    weight: int = 1


@dataclass
class Report:
    score: int
    verdict: str
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"score": self.score, "verdict": self.verdict,
                "findings": [asdict(f) for f in self.findings]}


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"[।.!?\n]+", text) if s.strip()]


def analyze(text: str) -> Report:
    """Analyze Bangla text and return findings with a 0-100 score.

    A higher score means the text sounds more AI-written. The score
    is a guide for editing, not a proof of authorship.
    """
    findings: list[Finding] = []
    text = str(text)

    for phrase in STOCK_PHRASES:
        if phrase in text:
            findings.append(Finding(
                "stock-phrase", phrase,
                "মুখস্থ লাইন বাদ দিয়ে নির্দিষ্ট কথাটা বলুন।", 3))

    for phrase in CHATBOT_RESIDUE:
        if phrase in text:
            findings.append(Finding(
                "chatbot-residue", phrase,
                "Chatbot-এর মোড়ক বাদ দিন, শুধু লেখাটা রাখুন।", 3))

    for formal, plain in OVER_FORMAL.items():
        if formal in text:
            findings.append(Finding(
                "over-formal", formal,
                f"সহজ শব্দ ব্যবহার করুন: ‘{plain}’।", 1))

    sadhu = [w for w in SADHU_FORMS if w in text]
    cholito = [w for w in CHOLITO_FORMS if re.search(rf"(^|\s){w}(\s|।|$)", text)]
    if sadhu and cholito:
        findings.append(Finding(
            "register-mix", ", ".join(sadhu[:3]),
            "সাধু আর চলিত মেশাবেন না; একটাই রীতি রাখুন।", 3))

    used_pronouns = {PRONOUNS[w] for w in re.findall(r"[\u0980-\u09FF]+", text)
                     if w in PRONOUNS}
    if len(used_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(used_pronouns)),
            "একই পাঠকের জন্য আপনি/তুমি/তুই একটাই রাখুন।", 3))


    for phrase in HINDI_STOCK + URDU_STOCK:
        if phrase in text:
            findings.append(Finding(
                "stock-phrase", phrase,
                "घिसा-पिटा वाक्य हटाकर असली बात कहें / گھسا پٹا جملہ ہٹا کر اصل بات کہیں۔", 3))
    for phrase in HINDI_CHATBOT + URDU_CHATBOT:
        if phrase in text:
            findings.append(Finding(
                "chatbot-residue", phrase,
                "चैटबॉट की परत हटाएँ, सिर्फ़ लेख रखें / چیٹ بوٹ کی تہہ ہٹائیں، صرف تحریر رکھیں۔", 3))
    for formal, plain in {**HINDI_OVER_FORMAL, **URDU_OVER_FORMAL}.items():
        if formal in text:
            findings.append(Finding(
                "over-formal", formal,
                f"आसान शब्द रखें / آسان لفظ رکھیں: ‘{plain}’।", 1))
    hindi_pronouns = {HINDI_PRONOUNS[w] for w in re.findall(r"[\u0900-\u097F]+", text)
                      if w in HINDI_PRONOUNS}
    if len(hindi_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(hindi_pronouns)),
            "एक ही पाठक के लिए आप/तुम/तू में से एक ही रखें।", 3))
    urdu_pronouns = {URDU_PRONOUNS[w] for w in URDU_PRONOUNS if w in text}
    if len(urdu_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(urdu_pronouns)),
            "ایک ہی قاری کے لیے آپ/تم/تو میں سے ایک ہی رکھیں۔", 3))


    lowered = text.lower()
    for phrase in ROMAN_STOCK:
        if phrase in lowered:
            findings.append(Finding(
                "stock-phrase", phrase,
                "Mukhustho line bad diye nirdishto kothata bolun.", 3))
    for phrase in ROMAN_CHATBOT:
        if phrase in lowered:
            findings.append(Finding(
                "chatbot-residue", phrase,
                "Chatbot-er morok bad din, shudhu lekhata rakhun.", 3))
    roman_pronouns = {ROMAN_PRONOUNS[w]
                      for w in re.findall(r"[a-z]+", lowered)
                      if w in ROMAN_PRONOUNS}
    if len(roman_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(roman_pronouns)),
            "Eki pathoker jonno apni/tumi/tui ektai rakhun.", 3))

    for marker in PASSIVE_MARKERS:
        if marker in text:
            findings.append(Finding(
                "passive", marker,
                "কে করেছে সেটা বলুন; কর্মবাচ্য কমান।", 1))

    sentences = _sentences(text)
    for sentence in sentences:
        words = sentence.split()
        if len(words) > 35:
            findings.append(Finding(
                "long-sentence", sentence[:40] + "…",
                "লম্বা বাক্য ভেঙে ছোট করুন।", 1))
        if sentence.count(" এবং ") >= 3 or sentence.count(",") >= 4:
            findings.append(Finding(
                "list-heavy", sentence[:40] + "…",
                "তালিকার মতো বাক্য ভেঙে স্বাভাবিক করুন।", 1))

    if len(sentences) >= 4:
        openings = [s.split()[0] for s in sentences if s.split()]
        repeated = {w for w in openings if openings.count(w) >= 3}
        for word in repeated:
            findings.append(Finding(
                "repeated-opening", word,
                "প্রতিটা বাক্য একই শব্দ দিয়ে শুরু করবেন না।", 1))

    raw = sum(f.weight for f in findings)
    score = min(100, raw * 8)
    if score == 0:
        verdict = "স্বাভাবিক শোনাচ্ছে"
    elif score < 30:
        verdict = "কিছুটা AI-এর মতো"
    elif score < 60:
        verdict = "বেশ AI-এর মতো"
    else:
        verdict = "খুবই AI-এর মতো"
    return Report(score=score, verdict=verdict, findings=findings)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="bangla-humanizer",
        description="Check Bangla, Roman Bangla, Hindi, and Urdu prose "
                    "for AI-sounding patterns.")
    parser.add_argument("file", nargs="?", help="text file (default: stdin)")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--version", action="version",
                        version=f"bangla-humanizer {__version__}")
    args = parser.parse_args(argv)

    try:
        text = (Path(args.file).read_text(encoding="utf-8")
                if args.file else sys.stdin.read())
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = analyze(text)
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Score: {report.score}/100 — {report.verdict}")
        for finding in report.findings:
            print(f"- [{finding.pattern}] {finding.match}: {finding.advice}")
        if not report.findings:
            print("কোনো সমস্যা পাওয়া যায়নি।")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
