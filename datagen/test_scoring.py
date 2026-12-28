"""Tests of the claim verdicts in datagen/scoring.py (scorer-v2). For each relaxed rule there is a
case that must now pass and a case that must still fail, so the scorer does not become too kind.

    .venv/Scripts/python datagen/test_scoring.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scoring as S  # noqa: E402


def sup(fact, claim, approx=False):
    return S.verdict(fact, claim, approx) == "supported"


def check(cond, msg):
    assert cond, msg


def test_diacritics_and_plural():
    ref = ("Insättning;Insättning dagskassa", "set")
    check(sup(ref, "Insattning;Insattning dagskassa"), "diacritics folded in a reference set")
    check(sup(("Petra Nyström", "text"), "Petra Nystrom"), "diacritics folded in a name")
    check(sup(("deposit_machine", "set"), "deposit machines"), "plural and underscore in a channel")
    check(not sup(ref, "Insattning;Lön"), "a reference that is not in the data still fails")
    check(not sup(("Petra Nyström", "text"), "Petra Nilsson"), "another surname still fails")


def test_set_parts():
    refs = ("Faktura 66502;Faktura 92992;Faktura 9798", "set")
    check(sup(refs, "Faktura"), "a shortened reference matches")
    check(not sup(refs, "Hyra"), "a reference that matches nothing fails")
    check(not sup(refs, "Faktura;Hyra"), "one matching and one non-matching item fails")
    chan = ("deposit_machine;cash_deposit", "set")
    check(sup(chan, "cash"), "a word of a channel matches")
    check(not sup(chan, "card"), "a channel that is not in the data fails")
    check(not sup(("international", "set"), "domestic transfer"), "a different channel fails")
    check(sup(("international", "set"), "international transfer"), "extra words in the claim match")
    check(not sup(("", "set"), "Faktura"), "a claim against an empty set fails")


def test_dates_and_months():
    check(sup(("2025-04-03", "date"), "2025"), "a year alone matches a date in that year")
    check(not sup(("2025-04-03", "date"), "2024"), "another year fails")
    check(not sup(("2025-04-03", "date"), "2025-04-04"), "another day still fails")
    w = ("2025-04", "text")
    check(sup(w, "April 2025"), "a month written out matches YYYY-MM")
    check(sup(w, "same month a year earlier"), "the phrase that restates the fact matches")
    check(not sup(w, "April 2024"), "another year fails")
    check(not sup(w, "May 2025"), "another month fails")
    check(sup(w, "2025-04"), "the value itself still matches")


def test_ratios():
    r = ("19.6912", "share")
    check(sup(r, "19", approx=True), "about 19 for 19.69")
    check(not sup(r, "17", approx=True), "about 17 for 19.69 fails")
    check(not sup(("3.4500", "share"), "2", approx=True), "about 2 for 3.45 fails")
    check(sup(("13.86", "share"), "13"), "13 years for 13.86")
    check(not sup(("13.86", "share"), "12"), "12 years for 13.86 fails")
    check(not sup(("1.2251", "share"), "0.2"), "20 percent as 0.2 is for the extractor, not the scorer")


def test_unchanged_rules():
    check(sup(("9310.00", "money"), "9310"), "amounts match")
    check(not sup(("9250.00", "money"), "9310"), "a wrong amount still fails")
    check(not sup(("no", "text"), ""), "an empty claim against 'no' is not accepted by the scorer")
    check(sup(("", "empty"), ""), "an empty field matches an empty claim")
    check(S.SCORER_VERSION.startswith("scorer-v"), "scorer has a version")


def main():
    test_diacritics_and_plural()
    test_set_parts()
    test_dates_and_months()
    test_ratios()
    test_unchanged_rules()
    print("all verdict tests passed")


if __name__ == "__main__":
    main()
