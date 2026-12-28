# Publication checks (spec step 11), dataset v1

Status on 2026-10-19.

All institution, company and club names are built from invented words containing q, x, z or w
(for example Qvarnex Sparbank, Zaxxomo Payments UAB, Qvarzilo Bygg AB, IK Zirpex), so they read as
made up and are very unlikely to be registered. "Fiktivbanken AB" is the spec's name for the bank.
Person names are ordinary given names and surnames, combined at random.

| Check | How | Result |
|---|---|---|
| Postal areas coarse | `readme.publication_checks`, every build | Pass: customer and ATM postal areas are three digits only |
| Institutions fictional | Names come only from the fictional lists in `names.py` (checked every build); web search on a sample of the invented words | Pass: no web hits for Qvarnex, Zelkora, Xorvinka, Zaxxomo, Qyntiva, Wobbelix, Qvarzilo, Zelkumba, Zirpex, Qartemo |
| "Fiktivbanken AB" | Web search | No hits for the name |
| Names where a collision would do harm, against Bolagsverket's company search | Manual lookup by the author, 2026-10-19 | **Pass: none of the 18 names found.** Fiktivbanken AB; the Swedish counterparty banks Qvarnex Sparbank, Zelkora Bank, Xorvinka Sparbank, Wexilo Bank, Zuntaby Bank, Qolmora Sparbank, Xambeta Bank, Zirpula Bank; the companies labelled crime (pass-through cases) Xorvulix Båtservice AB, Wexlulix Bilverkstad AB, Wyrkemo Import AB; and their counterparties Xeltora Städ AB, Xorvobo Transport AB, Quibumba Bilverkstad AB, Zuntitta Fastigheter AB, Qvarzulix Bilverkstad AB, Zompilo Import AB. |
| Other company names (about 985) | Not looked up | **Accepted as low risk.** They are built from the same invented roots (`publication_names.csv` lists them with their kind and root) and appear only in ordinary background activity, not in crime cases. Bolagsverket's web search blocks automated requests; its free API looks companies up by organisation number, not name. A possible later step is to check all names against Bolagsverket's free bulk file of company data, if it includes names. |
| Scope of the manual check | | The 18 names are those of this seed and build. If the generator changes which companies the cases use, check the new crime-case companies again. |
| README says everything is fictional, describes the files, gives licence and credit line | `readme.py`, every build | Done: `data/synthetic/v1/README.md` |

The web searches were ordinary web searches, not register lookups. They show the words are not
in common use, but they do not prove that no registered company has the name.
