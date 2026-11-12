# Task 21 verification of sample.jsonl (46 items)

Method: local corpus files searched with whitespace/quote-normalised substring match; web sources downloaded with curl and converted to text; every quote segment matched, then claim read against surrounding text.

Result: all 46 quotes appear in their source (items 1-46). Issues are about claim scope, locators and provenance, not fabricated quotes.

Issues
- 3: quote covers only liability; "must demonstrate understanding" is in the third subparagraph (not quoted).
- 7: text is in file handelsbanken_13-1783.txt, printed page header "12" precedes it, so locator "printed p. 13" looks off by one. "FFFS 2009:1" does not appear in the decision (it says penningtvattsforeskrifterna).
- 8: 5 kap. 3 sec. verified identical to bill; "5 kap. 4 sec. unchanged" not verified.
- 11: both quoted segments are on PDF p. 42, not 41-42.
- 18: quote is in the SIFMA letter but 21.41 hours/15 banks are in a different sentence; "USD 100bn assets" is not in this letter.
- 20: composite quote; foundations / small amounts parts of claim come from pp. 60-61, outside the quote.
- 25: absence claim ("no numeric detection rules") not shown by quote; report does list qualitative indicators.
- 33/32: lagen.nu shows PMFS 2020:3 superseded by PMFS 2026:1.
- 30-32: brochure is for businesses under county board supervision, not banks.
- 38: quote says "challenges"; claim says "realism is a concern" (paraphrase stretch).
- 39: Utrecht dspace URL returns a JS shell; verified on nature.com copy.
- 42: 68.6% is whole-dataset data-to-text rate (Table 2), Table 5 is on a 450-instance test set; "inflated" is the checker's inference.
