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
__version__ = "0.4.0"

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
    count: int = 1  # how many times the pattern occurs in the text


@dataclass
class Report:
    score: int
    verdict: str
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"score": self.score, "verdict": self.verdict,
                "findings": [asdict(f) for f in self.findings]}


def _normalized(text: str) -> str:
    """Collapse whitespace and drop zero-width joiners for matching.

    Drafts copied from chats and PDFs often carry double spaces,
    line breaks inside a phrase, or ZWNJ/ZWJ characters; the stock
    phrases are still there and should still be caught.
    """
    text = text.replace("\u200c", "").replace("\u200d", "")
    return re.sub(r"\s+", " ", text)


def _phrase_findings(findings, phrases, text, pattern, advice, weight):
    for phrase in phrases:
        count = text.count(phrase)
        if count:
            findings.append(Finding(pattern, phrase, advice, weight, count))


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"[।.!?\n]+", text) if s.strip()]


def analyze(text: str) -> Report:
    """Analyze Bangla text and return findings with a 0-100 score.

    A higher score means the text sounds more AI-written. The score
    is a guide for editing, not a proof of authorship.
    """
    if not isinstance(text, str):
        raise TypeError("analyze() expects a string")
    findings: list[Finding] = []
    text = _normalized(text)

    _phrase_findings(findings, STOCK_PHRASES, text, "stock-phrase",
                     "মুখস্থ লাইন বাদ দিয়ে নির্দিষ্ট কথাটা বলুন।", 3)
    _phrase_findings(findings, CHATBOT_RESIDUE, text, "chatbot-residue",
                     "Chatbot-এর মোড়ক বাদ দিন, শুধু লেখাটা রাখুন।", 3)
    for formal, plain in OVER_FORMAL.items():
        _phrase_findings(findings, [formal], text, "over-formal",
                         f"সহজ শব্দ ব্যবহার করুন: ‘{plain}’।", 1)

    sadhu = [w for w in SADHU_FORMS if w in text]
    # Token match, so a চলিত verb before a comma or quote still counts
    # ("সে করে, তারপর..."), which a whitespace-boundary regex missed.
    bangla_tokens = set(re.findall(r"[\u0980-\u09FF]+", text))
    cholito = [w for w in CHOLITO_FORMS if w in bangla_tokens]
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


    _phrase_findings(
        findings, HINDI_STOCK + URDU_STOCK, text, "stock-phrase",
        "घिसा-पिटा वाक्य हटाकर असली बात कहें / گھسا پٹا جملہ ہٹا کر اصل بات کہیں۔", 3)
    _phrase_findings(
        findings, HINDI_CHATBOT + URDU_CHATBOT, text, "chatbot-residue",
        "चैटबॉट की परत हटाएँ, सिर्फ़ लेख रखें / چیٹ بوٹ کی تہہ ہٹائیں، صرف تحریر رکھیں۔", 3)
    for formal, plain in {**HINDI_OVER_FORMAL, **URDU_OVER_FORMAL}.items():
        _phrase_findings(findings, [formal], text, "over-formal",
                         f"आसान शब्द रखें / آسان لفظ رکھیں: ‘{plain}’।", 1)
    hindi_pronouns = {HINDI_PRONOUNS[w] for w in re.findall(r"[\u0900-\u097F]+", text)
                      if w in HINDI_PRONOUNS}
    if len(hindi_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(hindi_pronouns)),
            "एक ही पाठक के लिए आप/तुम/तू में से एक ही रखें।", 3))
    # Token match: substring matching flagged تم inside تمام ("all")
    # and تو inside توجه ("attention") as pronouns.
    urdu_tokens = set(re.findall(r"[^\s،۔؟!,:;\"']+", text))
    urdu_pronouns = {URDU_PRONOUNS[w] for w in URDU_PRONOUNS
                     if " " not in w and w in urdu_tokens}
    if len(urdu_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(urdu_pronouns)),
            "ایک ہی قاری کے لیے آپ/تم/تو میں سے ایک ہی رکھیں۔", 3))


    lowered = text.lower()
    _phrase_findings(findings, ROMAN_STOCK, lowered, "stock-phrase",
                     "Mukhustho line bad diye nirdishto kothata bolun.", 3)
    _phrase_findings(findings, ROMAN_CHATBOT, lowered, "chatbot-residue",
                     "Chatbot-er morok bad din, shudhu lekhata rakhun.", 3)
    roman_pronouns = {ROMAN_PRONOUNS[w]
                      for w in re.findall(r"[a-z]+", lowered)
                      if w in ROMAN_PRONOUNS}
    if len(roman_pronouns) > 1:
        findings.append(Finding(
            "pronoun-mix", "/".join(sorted(roman_pronouns)),
            "Eki pathoker jonno apni/tumi/tui ektai rakhun.", 3))

    _phrase_findings(findings, PASSIVE_MARKERS, text, "passive",
                     "কে করেছে সেটা বলুন; কর্মবাচ্য কমান।", 1)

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

    # A phrase repeated five times is a stronger tell than one used
    # once, but cap the repeat bonus so one line cannot max the score.
    raw = sum(f.weight * min(f.count, 3) for f in findings)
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
    parser.add_argument(
        "--fail-above", type=int, metavar="SCORE",
        help="exit 1 when the score is at least SCORE (0-100), "
             "for use in scripts and CI")
    parser.add_argument("--version", action="version",
                        version=f"bangla-humanizer {__version__}")
    args = parser.parse_args(argv)

    try:
        text = (Path(args.file).read_text(encoding="utf-8")
                if args.file else sys.stdin.read())
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.fail_above is not None and not 0 <= args.fail_above <= 100:
        parser.error("--fail-above must be between 0 and 100")

    report = analyze(text)
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Score: {report.score}/100 — {report.verdict}")
        for finding in report.findings:
            print(f"- [{finding.pattern}] {finding.match}: {finding.advice}")
        if not report.findings:
            print("কোনো সমস্যা পাওয়া যায়নি।")
    if args.fail_above is not None and report.score >= args.fail_above:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
