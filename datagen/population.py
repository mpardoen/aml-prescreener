"""Step 3: customers with versions, accounts, counterparty pool, PEP list, screening runs.

Everything here uses internal integer indices; shuffled public IDs are assigned at export (step 8).
Amounts are integer öre.
"""
import difflib
from dataclasses import dataclass, field
from datetime import date, timedelta

import numpy as np

import config as C
import names as N
from calendar_se import window_dates
from rng import rng


def kr(x):
    return int(round(x * 100))


def rand_date(r, start, end):
    """Uniform date in [start, end]."""
    return start + timedelta(days=int(r.integers(0, (end - start).days + 1)))


def weighted(r, items, weights):
    w = np.asarray(weights, dtype=float)
    return items[int(r.choice(len(items), p=w / w.sum()))]


@dataclass
class Counterparty:
    idx: int
    name: str
    kind: str  # person / company
    bank: str
    bank_country: str
    iban_country: str
    swish_alias: str = ""
    category: str = ""  # merchant or biller category; blank otherwise
    role: str = ""  # internal: pool the party was drawn for (not exported)


@dataclass
class Account:
    idx: int
    cust: int
    product: str
    opened: date
    closed: date = None
    opening_balance: int = 0  # öre, balance at the start of the data (or 0 when opened later)
    overdraft: int = 0  # öre, positive number: balance may go down to -overdraft


@dataclass
class Customer:
    idx: int
    segment: str
    type: str  # private / business
    name: str
    birth_date: date = None
    reg_date: date = None
    sex: str = ""
    postal_area: str = ""
    co_address: bool = False
    onboarding: date = None
    versions: list = field(default_factory=list)  # dicts, sorted by valid_from
    accounts: list = field(default_factory=list)  # account indices; [0] is the main account
    profile: dict = field(default_factory=dict)  # generation parameters (not exported)
    case: str = ""  # internal case id when used by an injected case

    def version_at(self, d):
        v = None
        for x in self.versions:
            if x["valid_from"] <= d:
                v = x
        return v


class Population:
    def __init__(self):
        self.customers = []
        self.accounts = []
        self.cps = []
        self.pep_list = []  # dicts
        self.screenings = []  # dicts: cust, date, hits [(entry idx, score, matched_on)]
        self.pools = {}

    # --- counterparties ---
    def add_cp(self, **kw):
        cp = Counterparty(idx=len(self.cps), **kw)
        self.cps.append(cp)
        return cp.idx


def swish_alias(r):
    return "swish-" + "".join(r.choice(list("0123456789abcdef"), 12))


def person_name(r, sex=None):
    sex = sex or ("F" if r.random() < 0.5 else "M")
    first = (N.FIRST_F if sex == "F" else N.FIRST_M)[int(r.integers(len(N.FIRST_F if sex == "F" else N.FIRST_M)))]
    return sex, f"{first} {N.SURNAMES[int(r.integers(len(N.SURNAMES)))]}"


def se_bank(r):
    return weighted(r, N.BANKS_SE, N.BANK_WEIGHTS_SE)


def company_name(r, used, pattern=None, trade=None):
    for _ in range(1000):
        root = N.COMPANY_ROOTS[int(r.integers(len(N.COMPANY_ROOTS)))]
        if pattern:
            nm = pattern.format(r=root)
        else:
            t = trade or list(N.TRADES)[int(r.integers(len(N.TRADES)))]
            nm = f"{root} {t} AB"
        if nm not in used:
            used.add(nm)
            return nm
    raise RuntimeError("company names exhausted")


def build_counterparties(P):
    r = rng("population/counterparties")
    used = set()
    pools = P.pools
    pools["persons"] = []
    for _ in range(3600):
        _, nm = person_name(r)
        pools["persons"].append(P.add_cp(name=nm, kind="person", bank=se_bank(r), bank_country="SE",
                                         iban_country="SE", swish_alias=swish_alias(r), role="person"))
    pools["merchants"] = []
    for _ in range(260):
        k = weighted(r, N.MERCHANT_KINDS, [m[3] for m in N.MERCHANT_KINDS])
        pools["merchants"].append(P.add_cp(name=company_name(r, used, pattern=k[0]), kind="company", bank=se_bank(r),
                                           bank_country="SE", iban_country="SE", category=k[1], role="merchant"))
    pools["merchants_abroad"] = []
    for i in range(40):
        k = N.MERCHANT_KINDS[[0, 3, 4, 5, 10, 6][i % 6]]
        ctry = ["ES", "DE", "IT", "GR", "PT", "FR", "TH", "HR"][i % 8]
        pools["merchants_abroad"].append(P.add_cp(name=company_name(r, used, pattern=k[0]).replace(" AB", "") + f" ({ctry})",
                                                  kind="company", bank=f"Card network acquirer ({ctry})", bank_country=ctry,
                                                  iban_country=ctry, category=k[1], role="merchant_abroad"))
    pools["billers"] = {}
    for k in N.BILLER_KINDS:
        pools["billers"][k[1]] = [P.add_cp(name=company_name(r, used, pattern=k[0]), kind="company", bank=se_bank(r),
                                           bank_country="SE", iban_country="SE", category=k[1], role="biller")
                                  for _ in range(14)]
    pools["employers"] = [P.add_cp(name=company_name(r, used), kind="company", bank=se_bank(r), bank_country="SE",
                                   iban_country="SE", role="employer") for _ in range(130)]
    pools["businesses"] = [P.add_cp(name=company_name(r, used), kind="company", bank=se_bank(r), bank_country="SE",
                                    iban_country="SE", role="business") for _ in range(420)]
    pools["foreign_persons"] = []
    for i in range(170):
        bank, ctry = N.BANKS_FOREIGN["remit"][i % len(N.BANKS_FOREIGN["remit"])]
        _, nm = person_name(r)
        pools["foreign_persons"].append(P.add_cp(name=nm, kind="person", bank=bank, bank_country=ctry,
                                                 iban_country=ctry, role="foreign_person"))
    pools["foreign_pi"] = []  # accounts at foreign payment institutions; used by background and cases alike
    for i in range(60):
        key = ["LT_PI", "LT_PI", "BE_PI", "EE_PI"][i % 4]
        bank, ctry = N.BANKS_FOREIGN[key][i % len(N.BANKS_FOREIGN[key])]
        _, nm = person_name(r)
        pools["foreign_pi"].append(P.add_cp(name=nm, kind="person", bank=bank, bank_country=ctry,
                                            iban_country=ctry, role="foreign_pi"))
    pools["foreign_companies"] = []
    for i in range(50):
        bank, ctry = N.BANKS_FOREIGN["remit"][i % len(N.BANKS_FOREIGN["remit"])]
        nm = company_name(r, used).replace(" AB", [" Sp. z o.o.", " Ltd", " GmbH", " Oy", " AS"][i % 5])
        pools["foreign_companies"].append(P.add_cp(name=nm, kind="company", bank=bank, bank_country=ctry,
                                                   iban_country=ctry, role="foreign_company"))
    agency = lambda nm, cat: P.add_cp(name=nm, kind="company", bank="Statens betalningssystem", bank_country="SE",
                                      iban_country="SE", category=cat, role="agency")
    pools["pension"] = agency("Allmän pension (utbetalning)", "pension")
    pools["student_aid"] = agency("Statligt studiestöd (utbetalning)", "student aid")
    pools["tax"] = agency("Skattekonto", "tax")
    pools["acquirer"] = P.add_cp(name="Qartemo Kortinlösen AB", kind="company", bank=se_bank(r), bank_country="SE",
                                 iban_country="SE", category="card settlement", role="acquirer")


BG_FOREIGN_PI = 40  # foreign_pi[:40] for background, the rest kept unused for cases needing a new party


# --- customers ---
SEG_AGE = {"salaried": (25, 64), "student": (18, 24), "pensioner": (65, 92), "low_activity": (20, 85),
           "sole_trader": (26, 66)}


def segment_list():
    out = []
    for s, share in C.SEGMENTS.items():
        out += [s] * int(round(share * C.N_CUSTOMERS))
    assert len(out) == C.N_CUSTOMERS, len(out)
    return out


def quiet(d):
    return d in C.QUIET_SCREENING_DAYS


def pick_day(r, start, end):
    for _ in range(100):
        d = rand_date(r, start, end)
        if not quiet(d):
            return d
    raise RuntimeError("no non-quiet day")


W1_START, W1_END = C.WINDOWS[0][0].date(), C.WINDOWS[0][1].date()
W2_START, W2_END = C.WINDOWS[1][0].date(), C.WINDOWS[1][1].date()
REF_DATE = W1_START


def build_customers(P):
    r = rng("population/customers")
    segs = segment_list()
    r.shuffle(segs)
    used_company = {P.cps[i].name for i in range(len(P.cps))}
    for i, seg in enumerate(segs):
        ctype = "business" if seg in C.BUSINESS_SEGMENTS else "private"
        c = Customer(idx=i, segment=seg, type=ctype, name="")
        c.postal_area = weighted(r, [a for a, _ in N.POSTAL_AREAS], [w for _, w in N.POSTAL_AREAS])
        if ctype == "private":
            c.sex, c.name = person_name(r)
            lo, hi = SEG_AGE[seg]
            age = int(r.integers(lo, hi + 1))
            c.birth_date = date(REF_DATE.year - age, 1, 1) + timedelta(days=int(r.integers(0, 365)))
            c.co_address = bool(r.random() < (0.08 if seg == "student" else 0.02))
            # accounts are often opened in the teens; never later than two months before the data
            earliest = min(max(date(c.birth_date.year + 15, 1, 1), date(1990, 1, 1)), REF_DATE - timedelta(days=60))
        else:
            trade = list(N.TRADES)[int(r.integers(len(N.TRADES)))]
            c.name = company_name(r, used_company, trade=trade)
            c.reg_date = rand_date(r, date(1998, 1, 1), date(2024, 6, 30))
            c.profile["trade"] = trade
            earliest = min(c.reg_date + timedelta(days=14), REF_DATE - timedelta(days=60))
        u = r.random()
        if u < C.NEW_CUSTOMER_SHARE / 2:
            c.onboarding = pick_day(r, W1_START + timedelta(days=10), W1_END - timedelta(days=60))
        elif u < C.NEW_CUSTOMER_SHARE:
            c.onboarding = pick_day(r, W2_START, W2_END - timedelta(days=60))
        else:
            c.onboarding = rand_date(r, earliest, REF_DATE - timedelta(days=30))
        P.customers.append(c)


def initial_fields(r, c):
    """Declared fields at the first version."""
    seg = c.segment
    p = c.profile
    f = {"occupation": "", "risk_class": "low", "purpose": "", "expected_turnover": None, "cash_use": "no",
         "pep": "no", "pep_role": ""}
    if seg == "salaried":
        f["occupation"] = N.OCCUPATIONS[int(r.integers(len(N.OCCUPATIONS)))]
        f["purpose"] = "salary and everyday expenses"
    elif seg == "student":
        f["occupation"] = "student"
        f["purpose"] = "studies and everyday expenses"
    elif seg == "pensioner":
        f["occupation"] = "pensioner"
        f["purpose"] = "pension and everyday expenses"
        f["cash_use"] = "yes" if r.random() < 0.25 else "no"
    elif seg == "low_activity":
        f["occupation"] = ["", "unemployed", "on parental leave", "self-employed abroad", "retired abroad",
                           N.OCCUPATIONS[int(r.integers(len(N.OCCUPATIONS)))]][int(r.integers(6))]
        f["purpose"] = ["savings", "salary and everyday expenses", "occasional payments"][int(r.integers(3))]
    elif seg == "sole_trader":
        trade, cash = p["sole_trade"]
        f["occupation"] = f"sole trader: {trade}"
        f["purpose"] = "business operations (sole trader) and private expenses"
        f["cash_use"] = "yes" if cash else "no"
        f["risk_class"] = "medium" if cash else "low"
    else:
        f["occupation"] = N.TRADES[p["trade"]]
        f["purpose"] = "business operations"
        f["cash_use"] = "no"
    if r.random() < 0.06:
        f["risk_class"] = "medium" if f["risk_class"] == "low" else "high"
    if r.random() < 0.03 and seg != "sole_trader":
        f["cash_use"] = "yes"
    # Expected monthly turnover: sometimes out of date (declared long ago, never revised).
    inc = p.get("monthly_income", 0)
    factor = r.uniform(0.85, 1.3) if r.random() > 0.25 else r.uniform(0.3, 0.7)
    f["expected_turnover"] = int(round(max(1000, inc / 100 * factor), -3))
    if r.random() < 0.04:
        f["pep"] = ""
    return f


def build_profiles(P):
    """Generation parameters per customer: income, billers, contacts, merchants, business partners."""
    pools = P.pools
    for c in P.customers:
        r = rng(f"population/profile/{c.idx}")
        p = c.profile
        seg = c.segment
        p["card_rate"] = {"salaried": 0.5, "student": 0.45, "pensioner": 0.3, "low_activity": 0.05,
                          "sole_trader": 0.6, "small_company": 0.35}[seg] * r.uniform(0.6, 1.4)
        p["merchants"] = list(r.choice(pools["merchants"], size=int(r.integers(12, 30)), replace=False))
        p["home_postal"] = c.postal_area
        p["friends"] = list(r.choice(pools["persons"], size=int(r.integers(4, 22)), replace=False))
        p["swish_rate"] = {"salaried": 0.15, "student": 0.24, "pensioner": 0.04, "low_activity": 0.02,
                           "sole_trader": 0.15, "small_company": 0.0}[seg] * r.uniform(0.5, 1.5)
        p["atm_rate"] = {"salaried": 0.025, "student": 0.03, "pensioner": 0.07, "low_activity": 0.01,
                         "sole_trader": 0.04, "small_company": 0.005}[seg] * r.uniform(0.5, 1.8)
        p["holiday_months"] = sorted(set(r.choice([6, 7, 8, 12, 2, 10], size=int(r.integers(0, 3)), replace=True).tolist()))
        if seg == "salaried":
            p["monthly_income"] = kr(r.lognormal(np.log(30000), 0.28))
            p["employer"] = int(r.choice(pools["employers"]))
        elif seg == "student":
            p["monthly_income"] = kr(r.uniform(11000, 14500))
            p["part_time"] = kr(r.uniform(3000, 9000)) if r.random() < 0.35 else 0
            if p["part_time"]:
                p["employer"] = int(r.choice(pools["employers"]))
            if r.random() < 0.18:
                p["parents_abroad"] = int(r.choice(pools["foreign_persons"]))
                p["parents_amount"] = kr(r.uniform(2000, 7000))
            elif r.random() < 0.5:
                p["parents_domestic"] = int(r.choice(pools["persons"]))
                p["parents_amount"] = kr(r.uniform(500, 3000))
        elif seg == "pensioner":
            p["monthly_income"] = kr(r.uniform(11000, 32000))
        elif seg == "low_activity":
            p["monthly_income"] = kr(r.uniform(0, 8000)) if r.random() < 0.4 else 0
            p["dormant_after"] = r.random() < 0.45
            p["activity"] = r.uniform(0.03, 0.25)
        elif seg == "sole_trader":
            trade = N.SOLE_TRADES[int(r.integers(len(N.SOLE_TRADES)))]
            p["sole_trade"] = trade
            p["monthly_income"] = kr(r.lognormal(np.log(60000 if trade[1] else 45000), 0.35))
            p["cash_share"] = r.uniform(0.25, 0.6) if trade[1] else 0.0
            p["clients"] = list(r.choice(pools["businesses"], size=int(r.integers(3, 15)), replace=False))
            p["suppliers"] = list(r.choice(pools["businesses"], size=int(r.integers(2, 6)), replace=False))
            p["deposit_machine"] = r.random() < 0.6
        else:
            p["monthly_income"] = kr(r.lognormal(np.log(220000), 0.55))
            p["clients"] = list(r.choice(pools["businesses"], size=int(r.integers(4, 25)), replace=False))
            p["suppliers"] = list(r.choice(pools["businesses"], size=int(r.integers(3, 10)), replace=False))
            p["employees"] = list(r.choice(pools["persons"], size=int(r.integers(1, 5)), replace=False))
            p["salary_each"] = kr(r.uniform(22000, 36000))
            p["seasonal"] = p["trade"] in N.SEASONAL_TRADES
            if r.random() < C.T3_TEXT_COMPANY_SHARE:
                p["group_company"] = int(r.choice(pools["businesses"]))
            if r.random() < 0.2:
                p["foreign_supplier"] = int(r.choice(pools["foreign_companies"]))
        if seg in ("salaried", "pensioner", "student", "low_activity"):
            p["billers"] = {cat: int(r.choice(pools["billers"][cat]))
                            for cat in ["utilities", "insurance", "rent", "loan"] if r.random() < {"utilities": 0.9, "insurance": 0.7, "rent": 0.55, "loan": 0.35}[cat]}
            if seg == "student":
                p["billers"].pop("loan", None)
            p["mobile"] = int(r.choice(pools["billers"]["utilities"]))
            if seg != "student" and r.random() < 0.10:
                p["remit_to"] = int(r.choice(pools["foreign_persons"]))
                p["remit_amount"] = kr(r.uniform(1500, 7000))
        if seg == "sole_trader":
            p["billers"] = {"utilities": int(r.choice(pools["billers"]["utilities"])),
                            "rent": int(r.choice(pools["billers"]["rent"]))}
            p["mobile"] = int(r.choice(pools["billers"]["utilities"]))
        p["savings_share"] = r.uniform(0.0, 0.15) if seg in ("salaried", "pensioner") else 0.0
        # Some young adults move money to their own account at a foreign payment institution.
        if seg in ("salaried", "student") and r.random() < 0.10:
            p["own_pi"] = int(r.choice(pools["foreign_pi"][:BG_FOREIGN_PI]))


def build_accounts(P):
    for c in P.customers:
        r = rng(f"population/accounts/{c.idx}")
        seg = c.segment
        opened = c.onboarding
        inc = c.profile.get("monthly_income", 0)
        new = opened >= W1_START
        def add(product, bal, od=0):
            a = Account(idx=len(P.accounts), cust=c.idx, product=product, opened=opened,
                        opening_balance=0 if new else bal, overdraft=od)
            P.accounts.append(a)
            c.accounts.append(a.idx)
        if c.type == "business":
            add("business account", kr(r.uniform(0.3, 2.0) * inc / 100), kr(r.choice([0, 0, 50000, 100000, 200000])))
            if r.random() < 0.4:
                add("business savings account", kr(r.uniform(0.5, 3.0) * inc / 100))
        else:
            od = kr(r.choice([0, 0, 0, 0, 5000, 10000, 20000])) if seg in ("salaried", "sole_trader") else 0
            add("personal account", kr(max(500, r.lognormal(np.log(max(inc / 100, 4000) * 0.6), 0.6))), od)
            if seg == "sole_trader":
                add("sole trader business account", kr(r.uniform(0.2, 1.5) * inc / 100))
            if seg in ("salaried", "pensioner") and r.random() < 0.65 or seg == "low_activity" and r.random() < 0.3:
                add("savings account", kr(r.lognormal(np.log(60000), 1.0)))


def build_versions(P):
    """Version 1 starts at the last KYC review before the data (or onboarding). Further reviews
    inside the windows start new versions; reviews that would fall in the gap move into window 2."""
    period = {"low": 36, "medium": 24, "high": 12}
    for c in P.customers:
        r = rng(f"population/versions/{c.idx}")
        f = initial_fields(r, c)
        if c.onboarding < W1_START:
            last = rand_date(r, max(c.onboarding, W1_START - timedelta(days=30 * period[f["risk_class"]])),
                             W1_START - timedelta(days=1))
        else:
            last = c.onboarding
        c.versions = [dict(valid_from=last, **f)]
        d = last
        while True:
            months = period[c.versions[-1]["risk_class"]]
            d = d + timedelta(days=int(30.4 * months + r.integers(-20, 21)))
            if d < W1_START:
                continue
            if W1_END <= d < W2_START:
                d = pick_day(r, W2_START + timedelta(days=5), W2_START + timedelta(days=90))
            if d >= W2_END:
                break
            if quiet(d):
                d += timedelta(days=3)
            nf = dict(c.versions[-1])
            nf["valid_from"] = d
            if r.random() < 0.6:  # turnover revised to roughly what the customer turns over now
                nf["expected_turnover"] = int(round(max(1000, c.profile.get("monthly_income", 0) / 100 * r.uniform(0.8, 1.25)), -3))
            if r.random() < 0.08:
                nf["risk_class"] = {"low": "medium", "medium": "low", "high": "medium"}[nf["risk_class"]]
            if c.segment == "salaried" and r.random() < 0.05:
                nf["occupation"] = N.OCCUPATIONS[int(r.integers(len(N.OCCUPATIONS)))]
            if nf["pep"] == "" and r.random() < 0.7:
                nf["pep"] = "no"
            c.versions.append(nf)


# --- PEP list and screening ---
def score_name(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def build_pep_list(P):
    r = rng("population/pep")
    roles = list(N.PEP_ROLES)
    entries = []
    def add(name, by, role, cat, linked, ctry, frm, to):
        entries.append(dict(idx=len(entries), name=name, birth_year=by, role=role, category=cat,
                            linked=linked, country=ctry, valid_from=frm, valid_to=to))
        return len(entries) - 1
    # Declared PEPs among customers are real list entries (consistent declarations, no alert).
    cand = [c for c in P.customers if c.type == "private" and c.segment in ("salaried", "pensioner")
            and not c.case]
    n_decl = int(round(C.DECLARED_PEP_SHARE * C.N_CUSTOMERS))
    for c in r.choice(cand, size=n_decl, replace=False):
        role = roles[int(r.integers(len(roles) - 1))]
        frm = rand_date(r, date(2014, 1, 1), date(2024, 12, 31))
        add(c.name, c.birth_date.year, role, "PEP", None, "SE", frm, None)
        for v in c.versions:
            v["pep"], v["pep_role"] = "yes", role
        c.profile["listed_pep"] = True
    peps = [e["idx"] for e in entries]
    while len(entries) < C.PEP_LIST_MIX["PEP"]:
        _, nm = person_name(r)
        role = roles[int(r.integers(len(roles)))]
        ctry = "SE" if role != "Member of a foreign national parliament" else ["NO", "FI", "DK", "DE", "EE", "PL"][int(r.integers(6))]
        frm = rand_date(r, date(2010, 1, 1), date(2027, 12, 31))
        to = None if r.random() < 0.8 else frm + timedelta(days=int(r.integers(400, 3000)))
        peps.append(add(nm, int(r.integers(1950, 1995)), role, "PEP", None, ctry, frm, to))
    for i in range(C.PEP_LIST_MIX["family member"]):
        pe = entries[int(r.choice(peps))]
        _, nm = person_name(r)
        rel = N.FAMILY_ROLES[int(r.integers(len(N.FAMILY_ROLES)))]
        if rel.startswith("spouse or partner"):
            nm = nm.split()[0] + " " + pe["name"].split()[-1]
        by = pe["birth_year"] + (int(r.integers(22, 40)) if rel.startswith("child") or rel.startswith("spouse of a child")
                                 else -int(r.integers(22, 35)) if rel == "parent of" else int(r.integers(-6, 7)))
        add(nm, by, f"{rel} a PEP", "family member", pe["idx"], pe["country"], pe["valid_from"], pe["valid_to"])
    for i in range(C.PEP_LIST_MIX["close associate"]):
        pe = entries[int(r.choice(peps))]
        _, nm = person_name(r)
        rel = N.ASSOCIATE_ROLES[int(r.integers(len(N.ASSOCIATE_ROLES)))]
        add(nm, int(r.integers(1950, 1998)), f"{rel} a PEP", "close associate", pe["idx"], pe["country"],
            pe["valid_from"], pe["valid_to"])
    P.pep_list = entries


def make_namesakes(P):
    """A few background customers share a name with a list entry but not its birth year."""
    r = rng("population/namesakes")
    cand = [c for c in P.customers if c.type == "private" and not c.case and not c.profile.get("listed_pep")]
    targets = [e for e in P.pep_list if e["category"] == "PEP" and e["country"] == "SE" and e["valid_from"] < W1_START]
    for c in r.choice(cand, size=C.N_NAMESAKES, replace=False):
        e = targets[int(r.integers(len(targets)))]
        if abs(e["birth_year"] - c.birth_date.year) < 2:
            continue
        c.name = e["name"]
        c.profile["namesake_of"] = e["idx"]


def entry_active(e, d):
    # PEP status lasts at least 12 months after leaving the function.
    return e["valid_from"] <= d and (e["valid_to"] is None or d <= e["valid_to"] + timedelta(days=365))


def screen(P, c, d):
    """Screen customer c on date d. Returns hits with score >= the record floor."""
    hits = []
    by = c.birth_date.year if c.birth_date else None
    for e in P.pep_list:
        if not entry_active(e, d):
            continue
        s = score_name(c.name, e["name"])
        if s < 0.8:
            continue
        same_year = by is not None and by == e["birth_year"]
        sc = s * (1.0 if same_year else C.BIRTH_YEAR_MISMATCH_FACTOR)
        if sc >= C.SCREEN_RECORD_FLOOR:
            hits.append((e["idx"], round(sc, 3), "name + birth year" if same_year else "name"))
    return sorted(hits, key=lambda h: -h[1])


def run_screenings(P):
    """Every customer at onboarding and at each KYC review (each version start)."""
    P.screenings = []
    for c in P.customers:
        if c.type != "private":
            continue
        dates = sorted({c.onboarding} | {v["valid_from"] for v in c.versions})
        for d in dates:
            P.screenings.append(dict(cust=c.idx, date=d, hits=screen(P, c, d)))


def build(P=None):
    P = P or Population()
    build_counterparties(P)
    build_customers(P)
    build_profiles(P)
    build_accounts(P)
    build_versions(P)
    return P


def finish(P):
    """After cases have adjusted customers: PEP list, namesakes, screenings."""
    build_pep_list(P)
    make_namesakes(P)


def check(P):
    """Spec step 3 checks."""
    errors = []
    gap = (W1_END, W2_START)
    for c in P.customers:
        for v in c.versions:
            if gap[0] <= v["valid_from"] < gap[1]:
                errors.append(f"customer {c.idx}: version starts in the gap ({v['valid_from']})")
        if gap[0] <= c.onboarding < gap[1]:
            errors.append(f"customer {c.idx}: onboarded in the gap")
        if c.versions != sorted(c.versions, key=lambda v: v["valid_from"]):
            errors.append(f"customer {c.idx}: versions out of order")
    for a in P.accounts:
        if gap[0] <= a.opened < gap[1]:
            errors.append(f"account {a.idx}: opened in the gap")
    for role, holders in N.PEP_ROLES.items():
        if holders < 10:
            errors.append(f"PEP role '{role}' has few holders ({holders})")
    for e in P.pep_list:
        if e["category"] == "PEP" and e["role"] not in N.PEP_ROLES:
            errors.append(f"PEP list entry {e['idx']}: role not in the many-holder list")
    used = {}
    for e in P.pep_list:
        if e["category"] == "PEP":
            used[e["role"]] = used.get(e["role"], 0) + 1
    if min(used.values()) < 3:
        errors.append(f"some PEP role used fewer than 3 times in the list: {used}")
    return errors
