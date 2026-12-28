# Task 18 summary (written by orchestrator from the agent's final report; agent's Write was refused)

Status budget_exhausted (30 of 30 calls), 10 findings.

## Answer
No official source returns SFS or FFFS text "as of date X". Each holds either the current text or the original text only.

- **Riksdagen open data** (data.riksdagen.se/dokument/sfs-2017-630.text and .html, JSON/XML lists): current consolidated text only ("Ändrad: t.o.m. SFS 2026:1075"). Amending acts not available (sfs-2022-1537.text, sfs-2021-903.text returned 404). Reuse terms not fetched.
- **Regeringskansliet SFSR** (rkrattsbaser.gov.se/sfsr?bet=2017:630): register of every amendment with in-force date and scope (Omfattning). Full-text page (/sfst?bet=2017:630) is current text only. No date parameter or API found (/sfsr/api 404). beta.rkrattsbaser.gov.se exists; only its front page was fetched.
- **svenskforfattningssamling.se**: authentic original PDFs of each act from 2018-04-01 only (original 2017:630 not there). No consolidated text. Amending acts cite previous wording only as "Senaste lydelse <SFS>". PDF link on the landing page, e.g. /doc/20221537.html.
- **lagen.nu** (private site, secondary): the only source with per-amendment versions of the whole law, at /2017:630/konsolidering/<SFS no>. GET /api/v1/document/versions?uri=https://lagen.nu/2017:630 returned JSON with `ikraft` dates. Versions are keyed by SFS number and listed in SFS-number order, so sort on `ikraft` to pick a version. Bulk NDJSON and a git repo (github.com/staffanm/sfs, not opened). States that state legal text is not covered by copyright and reuse is encouraged. /data.json, /data.rdf and /konsolidering/2022-06-01 returned 404; `?version=2022-06-01` returned current text.
- **FI FFFS register** (fi.se/sv/vara-register/fffs/sok-fffs/2017/201711/): original PDF, each amending PDF (FFFS 2019:28, 2021:37, 2024:4), one consolidated PDF fs1711k.pdf ("Senast uppdaterad: 2024-03-12"; "endast den tryckta utgåvan gäller vid rättstillämpning"). No historical consolidations: a past state means applying amendments to the original by effective date. Page dates: 2020-01-01 (2019:28), 2022-01-01 (2021:37), 2024-03-26 (2024:4; not verified as in-force date).

## Test: 4 kap. 9 § lag (2017:630)
SFSR: amended by 2019:608, 2019:980, 2021:903 (in force 2021-11-10), 2022:1537 (in force 2023-01-01). SFS 2022:691 changed only 1 kap. 7 §; SFS 2023:831 only 7 kap. 20 §.

- **2022-06-01 (SFS 2021:903 wording):** "9 § Den fysiska personen, den juridiska personen, dess styrelseledamöter eller anställda får inte för kunden eller för någon utomstående obehörigen röja att en bedömning enligt 2 § utförs, ..."; list ends at item 5. Text from lagen.nu (secondary, confidence medium), corroborated by SFSR dates and the footnote "Senaste lydelse 2021:903" in SFS 2022:1537. Only first stycke and items 1-5 read.
- **2023-06-01 (SFS 2022:1537 wording):** "9 § En verksamhetsutövare eller den som är verksam hos verksamhetsutövaren får inte för en kund eller någon utomstående obehörigen röja ...". First stycke confirmed in the authentic PDF (SFS2022-1537.pdf, p. 2, "träder i kraft den 1 januari 2023"). Full text incl. item 6 ("i samverkan enligt 4 a kap.") from lagen.nu and current Riksdagen text; item 6 cut off at "uppgifter lämnas" in the lagen.nu extraction.

## Not found
- Commercial services (Notisum, Karnov, Zeteo, Norstedts): not tested.
- Reuse terms for data.riksdagen.se and rkrattsbaser.gov.se.
- Any official retrieval by date; historical FFFS consolidations; verified in-force date for FFFS 2024:4.

## Open questions
- Does beta.rkrattsbaser.gov.se or Lagrummet offer version history?
- Does the github.com/staffanm/sfs commit history match SFSR dates exactly?
- Why does lagen.nu omit SFS 2019:774, which SFSR lists (in force 2020-01-01 with transitional provisions)?
