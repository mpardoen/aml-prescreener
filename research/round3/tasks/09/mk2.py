import json
U="https://danskebank.com/-/media/danske-bank-com/pdf/investor-relations/tilsynsredegoerelser/redegoerelse-om-to-hvidvaskinspektioner-i-danske-bank-as-30-nov-2020.pdf"
F=[
dict(claim="Danish FSA report on two AML inspections of Danske Bank A/S (inspections 28-29 Mar/10 May 2019 on KYC and 12-13 Sept 2019 on transaction monitoring; report dated 30 Nov 2020 per file name): order (paabud) to investigate all alarms from suspicious transactions in a timely manner and to deal with backlogs of unprocessed alarms, and submit a plan.",
 quote_original="Banken får også et påbud om at sikre, at banken undersøger alle alarmer udløst af mistænkelige transaktioner rettidigt, og at banken behandler backlogs af ikke færdigbehandlede alarmer. Banken skal udarbejde og indsende en plan for, hvordan og hvornår dette vil være gennemført.",
 quote_en="The bank also receives an order to ensure that it investigates all alarms triggered by suspicious transactions in good time, and that it handles backlogs of alarms not fully processed. The bank must prepare and submit a plan for how and when this will be completed.",
 source_title="Redegørelse om to hvidvaskinspektioner i Danske Bank A/S",source_url=U,locator="p.2, 'Risikovurdering og sammenfatning', fifth reaction paragraph",published="2020-11-30",tier="regulator_decision",confidence="high",note="Hosted on Danske Bank investor site (FSA report). Date is from the file name, not the text. Text cites no statute section for this order (no footnotes in the extract). Sanction: order only, plus a reprimand (paatale) on monitoring omitting certain customer groups from before 2015 to end 2018. Pdftotext of the file shows 2 pages."),
dict(claim="Same report: reprimand (paatale) that electronic transaction monitoring omitted certain customer groups from before 2015 to end 2018.",
 quote_original="Endelig får banken en påtale for, at bankens elektroniske transaktionsovervågning i en periode fra før 2015 til slutningen af 2018 ikke omfattede visse grupper af kunder.",
 quote_en="Finally the bank receives a reprimand because the bank's electronic transaction monitoring, for a period from before 2015 to the end of 2018, did not cover certain groups of customers.",
 source_title="Redegørelse om to hvidvaskinspektioner i Danske Bank A/S",source_url=U,locator="p.2, last paragraph",published="2020-11-30",tier="regulator_decision",confidence="high",note="No statutory section cited."),
dict(claim="Danish FSA report of 11 Jan 2022 on Danske Bank transaction monitoring inspection (18 Aug-18 Dec 2020, with Duff & Phelps): orders on monitoring coverage (monitor from onboarding, all new transaction types, trade finance, Danske Invest Luxembourg); no alert-handling finding in the published text.",
 quote_original="Banken har herudover fået et påbud om at sikre en tilstrækkelig overvågning af trade finance i banken, herunder at udarbejde tilstrækkelige forretningsgange for undersøgelse af transaktioner på området.",
 quote_en="The bank has also received an order to ensure adequate monitoring of trade finance in the bank, including preparing adequate procedures for investigating transactions in the area.",
 source_title="Redegørelse vedrørende hvidvaskinspektion i Danske Bank A/S - transaktionsovervågning (11 January 2022)",source_url="https://danskebank.com/-/media/danske-bank-com/file-cloud/2022/1/redegorelse-hvidvaskinspektion-i-danske-bank-as--transaktionsovervaagning-11-janua.pdf",locator="p.2, Sammenfatning",published="2022-01-11",tier="regulator_decision",confidence="high",note="Negative/near-miss result: no alarm, backlog or documentation finding; no statute cited in text. Searched the text for alarm/dokument/registr terms: none."),
]
with open("findings.jsonl","a",encoding="utf-8") as f:
    for x in F: f.write(json.dumps(x,ensure_ascii=False)+"\n")
st=json.load(open("state.json"))
st["done"]+=["Danske Bank DK 2020 (two inspections)","Danske Bank DK Jan 2022","DK Danske 2022-10, 2024, 2025: no alert findings"]
st["calls_used"]=13
st["queue"]=["Other DK banks FSA reports (Saxo, Jyske, Nordea, Sydbank, Spar Nord, Lunar)","Norway: DNB 2021 NOK 400m (Finanstilsynet)","Finland: FIN-FSA bank AML sanctions (S-Pankki 2025 was NOT AML)","EU: BaFin N26 2024, Revolut LT 2025, DNB NL, CBI, Swedbank EE"]
json.dump(st,open("state.json","w"),indent=1)
