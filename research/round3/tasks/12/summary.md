# Task 12 summary

Answer: no public source found that gives implementable bank AML scenarios (condition + numeric threshold + look-back + segment) at supervisory or industry-body level.

- Swedish FI decisions (SEB 2020, Lansforsakringar 2022, Trustly 2022): scenario design described (generic per-scenario thresholds, per-product/per-counterparty thresholds, two-segment limit, alert-suppression windows 1 day to 12 months, 30 days quoted) but no numeric thresholds.
- FATF 2008 TF report: indicators qualitative; FATF/Egmont TBML 2021 not opened.
- Wolfsberg 2024: segmentation critique, ATL/BTL definitions, false-negative testing by e.g. 10% threshold drops; no rules.
- NVB ETP baseline (Dutch banks): peer-group profiles; example "past month cash total outside threshold"; thresholds explicit and documented; backtest and tune.
- Oracle docs (vendor): USD 10,000; lookback "typically two weeks or 30 days"; no numeric defaults.
- Engines: Marble (Elastic License 2.0, v1.11.0, 2026-10-08), Tazama (Apache-2.0, rule-901 v4.0.0, 2026-07-23), Jube (AGPL-3.0, no GitHub releases).
- Academic: AMLworld patterns (fan-in/out k>=2, cycles, scatter-gather), 6h/1d windows; synthetic only.

## Not found
- Numeric thresholds/look-backs in any FI decision.
- Egmont STR indicator list with thresholds; FATF/Egmont TBML 2021 text (fetch blocked).
- Primary regulator document specifying ATL/BTL method.
- Rule catalogues of Marble, Jube, Tazama beyond rule-901 README.
- Wolfsberg original-site PDF (mirror used); Part II 2025; TMNL methodology.

## Open questions
- Do Tazama configs or Marble docs ship default AML thresholds?
- Does AMLA draft guideline (corpus) address calibration?
- calls_used approximate (about 30 including curl batches).
