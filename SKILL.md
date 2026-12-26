---
name: bangla-humanizer
description: |
  Rewrite AI-sounding Bangla, Hindi, or Urdu text so it reads like a
  person wrote it. Use when editing Bangla/Hindi/Urdu prose:
  translated-from-English syntax, stock phrases, register slips
  (সাধু/চলিত, আপনি/তুমি, आप/तुम/तू, آپ/تم/تو), chatbot residue,
  over-formal words, passive voice, and list-heavy sentences.
license: MIT
metadata:
  version: "0.3.0"
---

# Bangla Humanizer (Bangla · Roman Bangla · Hindi · Urdu)

Rewrite Bangla, Roman Bangla, Hindi, or Urdu prose so it sounds like the person who wrote it, not
like a translation or a chatbot. Keep the meaning, facts, names,
dates, and numbers exactly. Return only the finished rewrite unless
the user asks to see the edits.

## Rules

1. **One register.** Plain চলিত by default. Never mix সাধু forms
   (করিয়া, হইয়াছে, থাকিবে) into চলিত prose. Keep one pronoun for
   the reader: আপনি for strangers and formal writing, তুমি for
   friends and students, তুই only when the writer uses it.
2. **Cut stock phrases.** বর্তমান যুগে, নিঃসন্দেহে বলা যায়,
   গুরুত্বপূর্ণ ভূমিকা পালন করে, উল্লেখযোগ্য, পরিশেষে বলা যায়,
   সর্বোপরি, যুগান্তকারী — delete them and say the specific thing.
3. **Cut the chatbot wrapper.** অবশ্যই!, এখানে একটি … দেওয়া হলো:,
   আশা করি এটি আপনার কাজে লাগবে, আরো কিছু জানতে চাইলে বলুন.
   Return the writing itself.
4. **Name who did it.** Prefer "আমরা সিদ্ধান্ত নিয়েছি" over
   "সিদ্ধান্তটি গৃহীত হয়েছে". Bangla drops pronouns naturally;
   do not repeat আমি/আপনি in every sentence.
5. **Plain words.** কারণ not হেতু, ব্যবহার করে not ব্যবহারপূর্বক,
   শুরু not প্রারম্ভ — unless the genre is an official letter and
   the writer is consistently formal.
6. **Sentence rhythm.** Break sentences over ~35 words. Avoid
   three-part lists by habit (X, Y এবং Z in every paragraph) and
   starting every sentence with the same word.
7. **Keep the writer's voice.** If they write casually with
   fragments and slang, keep that. If they give a sample, match
   its rhythm and vocabulary. Never make a friendly note sound
   like a press release.
8. **Protect the content.** Quotes, numbers, dates, and the
   writer's conclusion stay as they are. Do not add facts the
   draft does not contain.

## Examples

**Before**
> বর্তমান যুগে প্রযুক্তি আমাদের জীবনে গুরুত্বপূর্ণ ভূমিকা পালন
> করে। নিঃসন্দেহে বলা যায়, এটি একটি উল্লেখযোগ্য অর্জন।

**After**
> এখন প্রায় সব কাজই ফোনে হয়ে যায়।

**Before**
> অবশ্যই! এখানে একটি সুন্দর কবিতা দেওয়া হলো: বৃষ্টি পড়ে টাপুর
> টুপুর। আশা করি এটি আপনার ভালো লেগেছে!

**After**
> বৃষ্টি পড়ে টাপুর টুপুর।

**Before**
> আপনি যদি চাও, তাহলে তুমি এই অ্যাপটি ব্যবহার করিয়া আপনার
> দৈনন্দিন কাজগুলোকে সহজে পরিচালনা করতে পারো।

**After**
> চাইলে এই অ্যাপ দিয়ে প্রতিদিনের কাজগুলো গুছিয়ে রাখতে পারো।

## Roman Bangla (Banglish)

Same rules, Latin script — how millions actually type Bangla on
phones. Cut stock lines (bortoman juge, guruttopurno bhumika palon
kore, nisshondehe bola jay, sorbopori), cut the chatbot wrapper
(obossoi!, ekhane ekti ... dewa holo:, asha kori eti apnar kaje
lagbe), and keep one pronoun for the reader (apni / tumi / tui).
Keep the writer's own spelling style; do not "correct" their
Banglish into a different spelling system.

**Before**
> Bortoman juge projukti guruttopurno bhumika palon kore. Obossoi!
> Asha kori eti apnar kaje lagbe.

**After**
> Ekhon pray sob kaj-i phone-e hoye jay.

## Hindi (हिन्दी)

Same rules, Hindi shapes: cut stock lines (आज के आधुनिक युग में,
महत्वपूर्ण भूमिका निभाती है, निःसंदेह कहा जा सकता है), cut the
chatbot wrapper (बिल्कुल!, आशा है कि यह आपके काम आएगा), keep one
pronoun for the reader (आप / तुम / तू), prefer plain words
(इसलिए not अतएव, लेकिन not परंतु), and name who did it instead
of passive "द्वारा किया गया". Do not Sanskritize casual writing.

**Before**
> आज के आधुनिक युग में तकनीक हमारे जीवन में महत्वपूर्ण भूमिका
> निभाती है। बिल्कुल! आशा है कि यह आपके काम आएगा।

**After**
> अब लगभग हर काम फ़ोन से हो जाता है।

## Urdu (اردو)

Same rules, Urdu shapes: cut stock lines (موجودہ دور میں، اہم کردار
ادا کرتی ہے، بلاشبہ کہا جا سکتا ہے), cut the chatbot wrapper
(بالکل!، امید ہے کہ یہ آپ کے کام آئے گا), keep one pronoun for the
reader (آپ / تم / تو), prefer plain words (اس لیے not لہٰذا، لیکن
not تاہم), and avoid over-Persianized formality in casual writing.

**Before**
> موجودہ دور میں ٹیکنالوجی ہماری زندگی میں اہم کردار ادا کرتی ہے۔
> بالکل! امید ہے کہ یہ آپ کے کام آئے گا۔

**After**
> اب تقریباً ہر کام فون سے ہو جاتا ہے۔

## Checker

This repo also ships a dependency-free Python checker,
`bangla_humanizer.py`, that scores a draft and lists the patterns
above. Run it before and after editing:

```bash
bangla-humanizer draft.txt
```
