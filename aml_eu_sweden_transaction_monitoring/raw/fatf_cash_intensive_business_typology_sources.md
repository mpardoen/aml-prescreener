# Raw Sources — FATF typology: money laundering through cash-intensive businesses

Research date: 2026-07-04

## Important scoping note
There is **no single stand-alone FATF report titled "Money Laundering Through Cash-Intensive Businesses."**
The cash-intensive-business (CIB) typology is treated *within* several authoritative documents:
- FATF (2018) *Professional Money Laundering* — CIBs as a placement/layering vehicle (commingling, cash collectors).
- FFIEC BSA/AML Examination Manual — dedicated "Cash-Intensive Businesses" and "Independent ATM Owners/Operators" sections + Appendix F red-flag list (US regulator guidance, but the canonical CIB red-flag catalogue).
- European Commission Supra-National Risk Assessment (SNRA) — EU-specific CIB red-flag indicators and CIB classification.
- Swedish FIU (Finanspolisen) *Professional Money Launderers* report + Swedish National Risk Assessment — Sweden-specific CIB sectors.
This is flagged in the JSON (source_authority_tier + uncertain) so the FATF attribution is not overstated.

---

## Source 1 — FATF (July 2018), Professional Money Laundering
URL (report): https://www.fatf-gafi.org/content/dam/fatf/documents/Professional-Money-Laundering.pdf
URL (exec summary): https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/Professional-Money-Laundering-Executive-Summary.pdf
URL (landing): https://www.fatf-gafi.org/en/publications/Methodsandtrends/Professional-money-laundering.html
(Note: both PDFs returned HTTP 403 to WebFetch; content below is from FATF landing/search snippets and the Egmont/Money Laundering Watch summaries.)

Notes / quoted-in-summary:
- "Professional money launderers ... for a fee, help criminals launder the proceeds of crime."
- PMLs "leave little paper trail and are able to successfully layer illicit proceeds by depositing co-mingling funds using cash-intensive businesses."
- "When illicit proceeds are introduced as currency, they are usually passed over to a cash collector, who may ultimately deposit the cash into bank accounts, introducing the cash into the financial system through cash-intensive businesses, MVTS providers or casinos, or physically transporting the cash."
- Techniques cited: trade-based money laundering, account management mechanisms, underground/alternative banking platforms, proxy networks, cash-transport / cash-controller networks.

Supports JSON claims: main scheme = commingling of illicit cash with legitimate CIB revenue; role of cash collectors; CIBs as placement/layering channel.

---

## Source 2 — FFIEC BSA/AML Examination Manual, Cash-Intensive Businesses
URL: https://bsaaml.ffiec.gov/manual/RisksAssociatedWithMoneyLaunderingAndTerroristFinancing/29
URL (persons/entities): https://bsaaml.ffiec.gov/manual/PersonsAndEntities/08
URL (ATM operators): https://bsaaml.ffiec.gov/manual/RisksAssociatedWithMoneyLaunderingAndTerroristFinancing/12
URL (Appendix F red flags): https://bsaaml.ffiec.gov/manual/Appendices/07
(Direct WebFetch of /29 returned 403; content below via WebSearch extraction of the same pages.)

Quoted / paraphrased:
- "Some businesses and entities may be misused by money launderers to legitimize their illicit proceeds — for example, a criminal may own a cash-intensive business, such as a restaurant, and use it to launder currency from illicit criminal activities. The restaurant's currency deposits with its bank do not, on the surface, appear unusual because the business is legitimately a cash-generating entity. However, the volume of currency in a restaurant used to launder money will most likely be higher in comparison with similar restaurants in the area."
- Red flag: "the size and frequency of currency deposits increases rapidly with no corresponding increase in noncurrency deposits."
- ATM operators: "the source of funds used to replenish the ATM is a key risk factor"; red flag when "sources of currency for the ATM cannot be identified or confirmed through withdrawals from account, armored car contracts, lending arrangements, or other appropriate documentation."

Supports JSON claims: peer-comparison red flag (volume vs similar businesses in area); currency-vs-noncurrency divergence; ATM cash-source verification; restaurant as canonical example.

---

## Source 3 — European Commission SNRA CIB red flags (via Alessa summary)
URL: https://alessa.com/blog/cash-intensive-businesses/
(Alessa explicitly cites the European Commission report on CIB indicators.)

Red-flag indicators (financial institutions):
- Currency types/denominations misaligned with business profile.
- Disconnect between cash deposit volumes and other payment-method volumes without commercial justification.
- Non-cyclical cash patterns relative to normal business seasonality.
- Check deposits from similar nearby businesses without explanation.
- Large single cash deposits via ATM avoiding direct bank contact.
- Round-amount cash deposits in business accounts.
- Non-resident beneficial owners.
Accountants/legal: cash income inconsistent with inventory/sales records; fictitious invoices; front persons / inappropriate representatives.

Numeric thresholds:
- CTR-style reporting trigger referenced at transactions > $2,500 (US instrument-record context).
- Enhanced-monitoring indicator: customers depositing/withdrawing $5,000+ in currency on at least 10 business days within a 12-month period (FFIEC/exemption context).
- "Cash income threshold: 50% or more of business revenue from cash transactions" = working definition of a CIB.

EU CIB classification: bars, restaurants, construction, motor-vehicle retail, car washes, art/antique dealers, auction houses, pawnshops, jewelers, textile retail, liquor/tobacco stores, retail/night shops, gambling services.
US IRS CIB list: bail bonds, beauty shops, car washes, coin-operated amusements, convenience stores/bodegas, laundromats, scrap metal, taxicabs.

Supports JSON claims: EU red-flag catalogue; round-amount deposits; seasonality; 50%-cash CIB definition; $5k x 10-days pattern; CIB type lists (false-positive archetypes).

---

## Source 4 — Swedish FIU (Finanspolisen), Professional Money Launderers; Swedish NRA
URL (PML report): https://polisen.se/siteassets/dokument/finanspolisen/rapporter/professional-money-launderers-pmls-swe-fiu-report.pdf (returned 404 on fetch; used via WebSearch/UNODC compilation)
URL (Swedish NRA): https://polisen.se/siteassets/dokument/om-polisen/penningtvatt/national-risk-assessment-of-money-laundering-and-terrorist-financing-in-sweden_.pdf
URL (UNODC Sweden compilation): https://www.unodc.org/documents/corruption/WG-Prevention/Art_14_Prevention_of_money-laundering/Sweden.pdf

Notes:
- "Travel agencies, beauty parlours, tobacconists and kiosks are examples of businesses considered to be at increased risk of informal and unregistered hawala providers."
- "The currency exchange sector is inherently cash intensive, which is seen as attractive in money laundering schemes."
- County Administrative Board supervises "merchants and retailers, which accept and pay out cash amounting to 5000 Euro or more."

Supports JSON claims: Sweden-specific CIB sectors (kiosks, beauty parlours, tobacconists, currency exchange); link to hawala; EUR 5,000 cash-dealer supervision threshold (EU AMLD context).

---

## Source 5 — Operation Machinize (UK NCA, 2025) — concrete recent case
URL: https://www.nationalcrimeagency.gov.uk/news/operation-machinize-hundreds-of-barbershops-targeted-in-nca-coordinated-crackdown
URL (First AML analysis): https://www.firstaml.com/resources/operation-machinize-and-the-dirty-cash-behind-the-clippers/

Facts:
- Phase 1 (April 2025): 380 premises visited, freezing orders over bank accounts > £1m, 84 warrants executed, 35 arrests; ~265 cash-intensive premises across England including nail salons and vape shops; 10 shops shut.
- Machinize 2 (October 2025): 2,734 premises visited/raided, 924 arrests, > £10.7m suspected criminal proceeds seized, 450+ companies referred to Companies House. Described as largest UK operation of its kind.
- Targeted CIBs: barbershops, vape shops, nail bars, American-style sweet shops, car washes.
- Modus: "Crime gangs use them to enter cash into the financial system, mixing legitimate funds with criminal profits"; gangs "buy such businesses using the proceeds of crime, which provides them with a legitimate income and opportunities for money laundering."

Supports JSON claims: quantitative benchmarks (premises/arrests/seizures); modern CIB archetypes (barbershops, vape/sweet shops); dual money-laundering + modern-slavery link.

---

## Source 6 — Industry red-flag / false-positive framing
URLs:
- https://www.firstaml.com/resources/cash-intensive-businesses-and-their-red-flags/
- https://www.getfocal.ai/blog/cash-intensive-businesses
- https://financialcrimeacademy.org/cash-intensive-businesses/

Notes:
- Three main schemes: (1) commingling illicit funds with legitimate earnings; (2) front-business layering — overstate revenue then pay out "clean"; (3) property/integration into real estate.
- Red flags: structured deposits "just under $10,000 or local reporting thresholds"; "infrequent cash deposits despite high-cash business claims (e.g., depositing funds only twice a month while claiming 90% cash revenue)"; revenue vs capacity mismatch ("a local Italian shop reporting $80,000/month" without seating/hours to support it); tax filings not aligned with turnover.
- False-positive framing (First AML): "The point of source-of-funds checks isn't to trip up genuine clients, it's to identify when the story doesn't hold." Legitimate CIBs (restaurants, car washes, retail, salons) will naturally show high cash volumes; the discriminator is internal consistency (capacity, seasonality, POS/card ratio, sector peer norms), not cash volume alone.

Supports JSON claims: over-reporting-revenue scheme; structuring-under-threshold; capacity/peer sense-check; false-positive archetypes and how to separate them from real laundering.
