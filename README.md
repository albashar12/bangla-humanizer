# bangla-humanizer

[![Tests](https://github.com/albashar12/bangla-humanizer/actions/workflows/tests.yml/badge.svg)](https://github.com/albashar12/bangla-humanizer/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)

**Make AI-written Bangla, Roman Bangla, Hindi, and Urdu sound like a person wrote it.**

English has humanizer tools. Bangla, Hindi, and Urdu — spoken by
well over a billion people together — did not. AI-written Bangla fails in its own ways: it reads like a
translation, mixes সাধু and চলিত, switches between আপনি and তুমি,
and leans on stock lines like "বর্তমান যুগে… গুরুত্বপূর্ণ ভূমিকা
পালন করে". bangla-humanizer fixes exactly those.

## See it work

| Language | AI-sounding draft | Human version |
|---|---|---|
| Bangla | বর্তমান যুগে প্রযুক্তি আমাদের জীবনে গুরুত্বপূর্ণ ভূমিকা পালন করে। | এখন প্রায় সব কাজই ফোনে হয়ে যায়। |
| Hindi | आज के आधुनिक युग में तकनीक हमारे जीवन में महत्वपूर्ण भूमिका निभाती है। | अब लगभग हर काम फ़ोन से हो जाता है। |
| Urdu | موجودہ دور میں ٹیکنالوجی ہماری زندگی میں اہم کردار ادا کرتی ہے۔ | اب تقریباً ہر کام فون سے ہو جاتا ہے۔ |
| Roman Bangla | Bortoman juge projukti guruttopurno bhumika palon kore. Obossoi! Asha kori eti apnar kaje lagbe. | Ekhon pray sob kaj-i phone-e hoye jay. |

One skill, four ways of writing, no dependencies. Paste [SKILL.md](SKILL.md)
into your AI chat or agent, give it a draft, and get back writing
that sounds like a person. Or run the checker first to see exactly
what sounds machine-written and why.

It is two things in one repo:

1. **[SKILL.md](SKILL.md)** — an editing skill for AI agents
   (Claude Code, Codex, Cursor, or any chat): copy it in, paste a
   Bangla draft, get back prose that sounds human.
2. **`bangla_humanizer.py`** — a dependency-free Python checker
   that scores a draft 0–100 and lists every AI-sounding pattern
   it finds, with Bangla advice for fixing each one.

## Checker

```bash
pip install .
bangla-humanizer draft.txt
```

```text
Score: 48/100 — বেশ AI-এর মতো
- [stock-phrase] বর্তমান যুগে: মুখস্থ লাইন বাদ দিয়ে নির্দিষ্ট কথাটা বলুন।
- [stock-phrase] গুরুত্বপূর্ণ ভূমিকা পালন করে: মুখস্থ লাইন বাদ দিয়ে নির্দিষ্ট কথাটা বলুন।
```

For scripts and CI, `--fail-above SCORE` exits 1 when the score is
at least SCORE, and `--json` prints the findings (including how
many times each pattern occurs) as JSON.

Or from Python:

```python
from bangla_humanizer import analyze

report = analyze("অবশ্যই! এখানে একটি কবিতা দেওয়া হলো: বৃষ্টি পড়ে।")
print(report.score, report.verdict)
for finding in report.findings:
    print(finding.pattern, finding.match, finding.advice)
```

## What it catches

| Pattern | Example |
|---|---|
| Stock phrases | বর্তমান যুগে, নিঃসন্দেহে বলা যায়, সর্বোপরি |
| Chatbot residue | অবশ্যই!, আশা করি এটি আপনার কাজে লাগবে |
| Register mix | করিয়া … যাবে (সাধু + চলিত) |
| Pronoun mix | আপনি … তুমি for the same reader |
| Over-formal words | হেতু → কারণ, ব্যবহারপূর্বক → ব্যবহার করে |
| Passive voice | সিদ্ধান্তটি গৃহীত হয়েছে |
| Long / list-heavy sentences | 35+ words, comma chains |
| Repeated openings | every sentence starting the same way |

The score is an editing guide, not proof of who wrote a text.

## Skill

Copy [SKILL.md](SKILL.md) into your agent's skills folder or paste
it into a chat, then give it a Bangla draft. It rewrites in plain
চলিত, keeps one register and pronoun, cuts the stock phrases and
chatbot wrapper, and protects quotes, numbers, and conclusions.

## Languages

- **Bangla** — stock phrases, সাধু/চলিত and আপনি/তুমি register,
  chatbot residue, over-formal words, passive voice
- **Roman Bangla (Banglish)** — the Latin-script Bangla millions
  type every day: stock phrases, chatbot residue, and
  apni/tumi/tui register, with common spelling variants
- **Hindi** — stock phrases (आज के आधुनिक युग में…), आप/तुम/तू
  register, chatbot residue, over-Sanskritized words
- **Urdu** — stock phrases (موجودہ دور میں…), آپ/تم/تو register,
  chatbot residue, over-Persianized words

## Contributing

Bangla spelling and register vary by region (Bangladesh, West
Bengal, Assam). Issues with real examples — a sentence that sounds
wrong and how a person would say it — are the most useful
contribution. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. Made in Bangladesh 🇧🇩
