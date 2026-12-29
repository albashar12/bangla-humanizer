from bangla_humanizer import analyze, main


def patterns(text):
    return {f.pattern for f in analyze(text).findings}


def test_stock_phrase_detected():
    assert "stock-phrase" in patterns(
        "বর্তমান যুগে প্রযুক্তি গুরুত্বপূর্ণ ভূমিকা পালন করে।")


def test_chatbot_residue_detected():
    assert "chatbot-residue" in patterns(
        "অবশ্যই! এখানে একটি কবিতা দেওয়া হলো: বৃষ্টি পড়ে।")


def test_register_mix_detected():
    assert "register-mix" in patterns(
        "সে কাজটা করিয়া ফেলেছে এবং এখন বাড়ি যাবে।")


def test_pronoun_mix_detected():
    assert "pronoun-mix" in patterns(
        "আপনি যদি চাও, তাহলে তুমি এটা দেখতে পারো।")


def test_over_formal_detected():
    assert "over-formal" in patterns("বৃষ্টির হেতু অনুষ্ঠান বন্ধ।")


def test_passive_detected():
    assert "passive" in patterns("সিদ্ধান্তটি গৃহীত হয়েছে।")


def test_natural_text_scores_low():
    report = analyze("আজ বৃষ্টি হচ্ছে। আমি বাড়িতে বসে চা খাচ্ছি।")
    assert report.score == 0
    assert report.findings == []


def test_score_capped_at_100():
    text = " ".join(["বর্তমান যুগে নিঃসন্দেহে বলা যায় সর্বোপরি।"] * 20)
    assert analyze(text).score <= 100


def test_cli_json(capsys, tmp_path):
    path = tmp_path / "draft.txt"
    path.write_text("বর্তমান যুগে সবাই ফোন ব্যবহার করে।", encoding="utf-8")
    assert main([str(path), "--json"]) == 0
    out = capsys.readouterr().out
    assert "stock-phrase" in out

def test_hindi_stock_and_chatbot():
    found = patterns("आज के आधुनिक युग में तकनीक महत्वपूर्ण भूमिका निभाती है। बिल्कुल! आशा है कि यह आपके काम आएगा।")
    assert "stock-phrase" in found
    assert "chatbot-residue" in found


def test_hindi_pronoun_mix():
    assert "pronoun-mix" in patterns("आप चाहो तो तुम इसे देख सकते हो।")


def test_urdu_stock_and_chatbot():
    found = patterns("موجودہ دور میں ٹیکنالوجی اہم کردار ادا کرتی ہے۔ بالکل! امید ہے کہ یہ آپ کے کام آئے گا۔")
    assert "stock-phrase" in found
    assert "chatbot-residue" in found


def test_urdu_pronoun_mix():
    assert "pronoun-mix" in patterns("آپ چاہو تو تم اسے دیکھ سکتے ہو۔")

def test_roman_bangla_stock_and_chatbot():
    found = patterns("Bortoman juge projukti guruttopurno bhumika palon kore. Obossoi! Asha kori eti apnar kaje lagbe.")
    assert "stock-phrase" in found
    assert "chatbot-residue" in found


def test_roman_bangla_pronoun_mix():
    assert "pronoun-mix" in patterns("Apni jodi chao, tahole tumi eta dekhte paro.")


def test_natural_banglish_scores_low():
    report = analyze("aj brishti hochche, ami basay boshe cha khachchi.")
    assert report.score == 0


def test_roman_bangla_spelling_variants():
    # Banglish has no standard spelling; common variants must match too.
    found = patterns(
        "Din din briddhi pachche, ullakhjogyo hare. Obosshoi! "
        "Khushi holam sahajjo korte pere.")
    assert "stock-phrase" in found
    assert "chatbot-residue" in found


def test_roman_bangla_more_stock_phrases():
    found = patterns(
        "Sorbopori, eta ekta jugantokari boiprobik poriborton, "
        "ja notun digonto khule diyeche.")
    assert "stock-phrase" in found


def test_phrase_with_double_space_or_newline_detected():
    # Copied drafts often carry double spaces / line breaks mid-phrase.
    assert "stock-phrase" in patterns("বর্তমান  যুগে প্রযুক্তি।")
    assert "stock-phrase" in patterns("বর্তমান\nযুগে প্রযুক্তি।")
    assert "stock-phrase" in patterns("Bortoman  juge projukti.")


def test_register_mix_cholito_before_comma():
    assert "register-mix" in patterns("সে করিয়া ফেলল। সে করে, তারপর গেল।")


def test_urdu_pronoun_not_matched_inside_words():
    # تمام ("all") contains تم but is not the pronoun "you".
    report = analyze("تمام لوگ آپ کے ساتھ ہیں۔")
    assert "pronoun-mix" not in {f.pattern for f in report.findings}


def test_repeated_phrase_counts_and_scores_more():
    once = analyze("বর্তমান যুগে।")
    five = analyze("বর্তমান যুগে। " * 5)
    finding = next(f for f in five.findings if f.match == "বর্তমান যুগে")
    assert finding.count == 5
    assert five.score > once.score


def test_analyze_rejects_non_string():
    import pytest

    with pytest.raises(TypeError):
        analyze(None)  # type: ignore[arg-type]


def test_cli_fail_above(tmp_path):
    path = tmp_path / "draft.txt"
    path.write_text("বর্তমান যুগে সবাই ফোন ব্যবহার করে।", encoding="utf-8")
    assert main([str(path), "--fail-above", "10"]) == 1
    assert main([str(path), "--fail-above", "90"]) == 0
