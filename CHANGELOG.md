# Changelog

## 0.4.0 — 2026-12-29

- Phrase matching now ignores extra whitespace and zero-width
  joiners, so a stock phrase split by a double space or line break
  in a copied draft ("বর্তমান  যুগে") is still caught, in all four
  languages.
- Register-mix detection now tokenizes চলিত verbs, so "সে করে,
  তারপর…" counts (a comma after করে used to hide it).
- Urdu pronoun detection is token-based: تمام ("all") and توجه
  ("attention") no longer count as the pronouns تم/تو.
- Each finding carries a `count` of how often the pattern occurs,
  and repeats raise the score (capped, so one repeated line cannot
  max it alone).
- CLI: `--fail-above SCORE` exits 1 at or above the score, for
  scripts/CI. A non-UTF-8 input file now errors cleanly instead of
  a traceback, and `analyze()` raises TypeError for non-strings.

## 0.3.0 — 2026-12-26

- Roman Bangla (Banglish) support in the checker and skill: stock
  phrases, chatbot residue, and apni/tumi/tui pronoun mixing in
  Latin-script Bangla, matched case-insensitively with common
  spelling variants (pacche/pachche, obossoi/obosshoi, ...).

## 0.2.0 — 2026-12-22

- Added Hindi and Urdu support to the skill and checker: stock phrases, chatbot residue, pronoun/register mixing (आप/तुम/तू, آپ/تم/تو), and over-formal words, each with examples.

## 0.1.0 — 2026-12-22

- First release: SKILL.md editing skill for Bangla prose.
- `bangla_humanizer.py` checker: stock phrases, chatbot residue,
  register/pronoun mixing, over-formal words, passive voice,
  long/list-heavy sentences, repeated openings; 0–100 score,
  text and JSON output.
