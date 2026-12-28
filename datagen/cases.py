"""Step 5: injected cases (spec sections 7 and 8).

Each case picks a customer from the population, may adjust its declared fields or switch off
parts of its background (case overrides), and adds dated events. Showcases are placed by hand at
fixed dates. Senders, receivers and landlords come from the shared counterparty pool; only parties
that a rule needs to be new (R5) are taken from an unused part of the pool.

Timing: rules run at 06:00 on banking days, so each pattern is built to cross its thresholds only
inside the target batch period (Q1: Thu 2026-04-09 06:00 to Fri 06:00; Q2: Fri 2028-04-07 06:00
to Mon 2028-04-10 06:00). The final checks in alerts.py verify this.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

import config as C
import background as V
from background import currency, ev, tod
from calendar_se import local_date
from population import BG_FOREIGN_PI, kr
from rng import rng

QDAYS = {
    1: dict(pre=[date(2026, 4, 7), date(2026, 4, 8)], per=[date(2026, 4, 9)], bank=date(2026, 4, 9)),
    2: dict(pre=[date(2028, 4, 5), date(2028, 4, 6)], per=[date(2028, 4, 7), date(2028, 4, 8), date(2028, 4, 9)],
            bank=date(2028, 4, 7)),
}
QDATE = {1: date(2026, 4, 10), 2: date(2028, 4, 10)}


@dataclass
class Case:
    cid: str
    ctype: str
    label: str  # crime / legitimate / review needed
    queue: int = None  # target queue, None when the case must never reach a queue alert
    showcase: str = ""
    what: str = ""
    cust: int = None
    events: list = field(default_factory=list)
    rules: set = field(default_factory=set)  # rules the queue alert must carry (exact for showcases)
    history_rules: list = field(default_factory=list)  # [(batch date, rules)] for expected history alerts
    post_pep: object = None  # callback after the PEP list exists
    never_alerted: bool = False


class Builder:
    """Helpers to place one case's events. Times are drawn from the background time-of-day
    distribution of the channel; only the order inside a pattern is constrained (after/before,
    in seconds since local midnight), so injected and background timestamps look alike."""

    def __init__(self, P, case):
        self.P, self.case = P, case
        self.r = rng(f"case/{case.cid}")
        self.c = P.customers[case.cust]
        self.acc = self.c.accounts[0]  # sole traders: their business account
        if self.c.segment == "sole_trader":
            self.acc = next(a for a in self.c.accounts if P.accounts[a].product == "sole trader business account")

    def add(self, d, ch, direction, amount_sek, cp=None, ref="", atm_area="", after=None, before=None, at=None, soft=False):
        """Place one event; returns the second of the day it was placed at. A soft event is
        dropped, like a declined background payment, when the balance does not cover it."""
        amt = kr(amount_sek)
        cur, cur_amount = "", 0
        if ch == "international":
            cur, rate = currency(self.P.cps[cp].bank_country)
            cur_amount = round(amt / rate)
        secs = at if at is not None else tod(self.r, ch, after, before)
        e = ev(d, secs, self.acc, ch, direction, amt, cp=cp, ref=ref, cur=cur, cur_amount=cur_amount,
               atm_area=atm_area, case=self.case.cid)
        if soft:
            e["soft"] = True
        self.case.events.append(e)
        return secs

    def text(self, choices):
        return choices[int(self.r.integers(len(choices)))]

    def persons(self, n):
        return [int(x) for x in self.r.choice(self.P.pools["persons"], size=n, replace=False)]

    def business(self):
        return int(self.r.choice(self.P.pools["businesses"]))

    def new_foreign_pi(self, country=None):
        """A foreign payment-institution account never used before (R5 needs a new party)."""
        pool = self.P.pools["foreign_pi"][BG_FOREIGN_PI:]
        used = self.P.pools.setdefault("_used_pi", set())
        for cp in pool:
            if cp not in used and (country is None or self.P.cps[cp].bank_country == country):
                used.add(cp)
                return cp
        raise RuntimeError("no unused foreign payment-institution party left")

    def suppress(self, a, b, kinds):
        self.c.profile.setdefault("suppress", []).append((a, b, set(kinds)))

    def amounts(self, n, lo, hi, step=1):
        return [round(float(self.r.uniform(lo, hi)) / step) * step for _ in range(n)]


H = 3600
MIN_GAP = 600  # ten minutes between a receipt and the payment that forwards it


# --- typologies ---
def swish_in(b, d, senders, amounts, texts=V.SWISH_COMMON, before=None, after=None):
    """Receipts on day d; returns the latest second used."""
    last = 0
    for cp, a in zip(senders, amounts):
        last = max(last, b.add(d, "swish", "in", a, cp=cp, ref=b.text(texts), before=before, after=after))
    return last


def t1_mule(b, q, intl=True, fixed=None, n=(3, 4, 7), amt=(4300, 4990)):
    """Swish mule: many receipts from different senders, forwarded the same day."""
    pre, per = QDAYS[q]["pre"], QDAYS[q]["per"]
    mule_period(b, QDATE[q] - timedelta(days=110), QDATE[q] - timedelta(days=3))
    chain = b.persons(3)  # next accounts in the chain (domestic)
    if q == 1:
        days = [pre[0], pre[1], per[0]]
    else:
        days, n = [pre[1], per[0], per[1], per[2]], (4, 5, 5, 4)
    senders = b.persons(sum(n))
    amounts = [fixed] * sum(n) if fixed else b.amounts(sum(n), *amt, step=10)
    k, carry = 0, 0
    for i, d in enumerate(days):
        got = sum(amounts[k:k + n[i]])
        s, a = senders[k:k + n[i]], amounts[k:k + n[i]]
        k += n[i]
        if intl and d == QDAYS[q]["bank"]:
            # out in banking hours after the day's receipts, and within 24 h of the previous
            # evening's receipts, which are carried over
            t_int = tod(b.r, "international", 13 * H, 16 * H)
            swish_in(b, d, s, a, before=t_int - MIN_GAP)
            total = got + carry
            send = total - total % 1000 - (1000 if q == 1 else 2000)
            b.add(d, "international", "out", send, cp=b.new_foreign_pi("LT"), ref=b.text(V.INTL_OUT_TEXTS), at=t_int)
            if q == 1:
                b.add(d, "atm", "out", 1000, ref="Uttag", atm_area=b.c.postal_area, after=t_int)
            carry = 0
        elif q == 2 and i == 0:
            swish_in(b, d, s, a, after=16 * H)  # Thursday evening: forwarded with Friday's money
            carry = got
        else:
            last = swish_in(b, d, s, a, before=22 * H)
            send = got - got % 100 - 300
            b.add(d, "swish", "out", send, cp=chain[i % 3], ref=b.text(V.SWISH_COMMON), after=last + MIN_GAP)


def mule_period(b, start, end):
    """No everyday spending; the balance is kept low by cash withdrawals at ATMs within the daily
    limit (dropped when the money is not there)."""
    b.suppress(start, end + timedelta(days=3), {"everyday"})
    d = start
    while d <= end:
        if b.r.random() < 0.3:
            b.add(d, "atm", "out", float(b.r.choice([2000, 3000, 4000, 5000])), ref="Uttag",
                  atm_area=b.c.postal_area, soft=True)
        d += timedelta(days=1)


def t2_structuring(b, deposits, onward=None):
    """Cash deposits under the internal limit; onward international transfer to an old party."""
    for d, amount, ch in deposits:
        b.add(d, ch, "in", amount, ref=b.text(V.CASH_TEXTS))
    if onward:
        (d0, a0), (d1, a1) = onward  # an earlier small transfer makes the party not new
        cp = int(b.r.choice(b.P.pools["foreign_persons"]))
        b.add(d0, "international", "out", a0, cp=cp, ref="Family support")
        b.add(d1, "international", "out", a1, cp=cp, ref="Family support")


def t3_pass_through(b, d, amount, text_in="koncernlån", text_out="koncernlån"):
    src, dst = b.business(), b.business()
    t = b.add(d, "domestic_transfer", "in", amount, cp=src, ref=text_in, before=15 * H)
    b.add(d, "domestic_transfer", "out", amount - 10000, cp=dst, ref=text_out, after=t + MIN_GAP, before=t + 8 * H)


def t4_fast_exit(b, d, amount_in, amount_out, country="LT"):
    victim = b.persons(1)[0]
    t = b.add(d, "domestic_transfer", "in", amount_in, cp=victim, ref=b.text(V.TRANSFER_IN_TEXTS), before=14 * H)
    b.add(d, "international", "out", amount_out, cp=b.new_foreign_pi(country), ref=b.text(V.INTL_OUT_TEXTS),
          after=t + MIN_GAP)


# --- look-alikes ---
def l1_deposits(b, days, centre=9500, spread=200):
    for d in days:
        b.add(d, "deposit_machine", "in", round(float(b.r.uniform(centre - spread, centre + spread)) / 10) * 10,
              ref=b.text(V.TAKINGS_TEXTS))


def l1_days(q):
    return {1: [date(2026, 4, 5), date(2026, 4, 7), date(2026, 4, 9)],
            2: [date(2028, 4, 4), date(2028, 4, 7), date(2028, 4, 9)]}[q]


def l1(b, q, history=()):
    for days in history:
        b.suppress(days[0] - timedelta(days=8), days[-1] + timedelta(days=2), {"cash"})
        l1_deposits(b, days)
    days = l1_days(q)
    b.suppress(days[0] - timedelta(days=8), QDATE[q], {"cash"})
    l1_deposits(b, days)


def l2_club(b, q):
    pre, per = QDAYS[q]["pre"], QDAYS[q]["per"]
    members = b.persons(12)
    members.append(members[0])  # one member pays twice
    fees = [float(b.r.choice([600, 800, 1200])) for _ in members]
    club = V.CLUBS[int(b.r.integers(len(V.CLUBS)))]
    texts = [f"Medlemsavgift {club}", f"Avgift {club}", "Träningsavgift", "Medlemsavgift", "", "Swish"]
    plan = [(pre[0], 3), (pre[1], 4), (per[0], 6)] if q == 1 else [(per[0], 4), (per[1], 5), (per[2], 4)]
    k = 0
    for d, n in plan:
        swish_in(b, d, members[k:k + n], fees[k:k + n], texts=texts)
        k += n


def l3_inheritance(b, q):
    d = QDAYS[q]["bank"]
    b.suppress(d - timedelta(days=200), d, {"initiated"})
    estate = b.persons(1)[0]
    children = b.persons(3)
    total = round(float(b.r.uniform(560000, 760000)), -3)
    t = b.add(d, "domestic_transfer", "in", total, cp=estate, ref="Arvskifte dödsbo", before=16 * H)
    share = round(total * 0.31, -3)
    for ch in children:
        b.add(d, "domestic_transfer", "out", share, cp=ch, ref=b.text(["Arv", "Arv", ""]), after=t + MIN_GAP)


def l4_rent(b, q):
    d = QDAYS[q]["bank"]
    parents = b.c.profile.get("parents_abroad") or int(b.r.choice(b.P.pools["foreign_persons"]))
    b.c.profile["parents_abroad"] = parents
    b.c.profile.setdefault("parents_amount", kr(float(b.r.uniform(2000, 5000))))
    amt_in = round(float(b.r.uniform(51000, 58000)), -2)
    t = b.add(d, "international", "in", amt_in, cp=parents, ref=b.text(["Rent", "Hyra", "For studies"]))
    landlord = b.persons(1)[0]
    b.add(d, "domestic_transfer", "out", round(amt_in * 0.92, -2), cp=landlord, ref="Hyra", after=t + MIN_GAP)


def l4b_car(b, q):
    """A car sold to a buyer whose family chip in by Swish on one day; the car loan is paid off
    the same evening."""
    per = QDAYS[q]["per"]
    buyers = b.persons(9)
    senders = buyers + buyers[:2]
    amounts = b.amounts(11, 6000, 9500, step=500)
    day = per[0] if q == 1 else per[1]
    t_out = tod(b.r, "domestic_transfer", 20 * H, 23 * H)
    swish_in(b, day, senders, amounts, texts=V.CAR_TEXTS, before=t_out - MIN_GAP)
    loan = b.c.profile.get("billers", {}).get("loan") or int(b.r.choice(b.P.pools["billers"]["loan"]))
    total = sum(amounts)
    b.add(day, "domestic_transfer", "out", total - total % 1000 - 4000, cp=loan, ref="Lösen billån", at=t_out)


def l5_season(b, q):
    d = QDAYS[q]["bank"]
    b.suppress(d - timedelta(days=195), d - timedelta(days=1), {"all"})
    b.suppress(d, d + timedelta(days=3), {"business_in", "business_out"})
    clients = [int(x) for x in b.r.choice(b.c.profile["clients"], size=min(3, len(b.c.profile["clients"])), replace=False)]
    last = 0
    for cp in clients:
        last = max(last, b.add(d, "bankgiro", "in", round(float(b.r.uniform(25000, 40000)), 2), cp=cp,
                               ref=f"Faktura {int(b.r.integers(1000, 99999))}"))
    for cp in b.c.profile["suppliers"][:2]:
        b.add(d, "bankgiro", "out", round(float(b.r.uniform(18000, 26000)), 2), cp=int(cp),
              ref=f"OCR {int(b.r.integers(10**9, 10**10))}", after=last)


# --- customer selection and patching ---
def age_on(c, d):
    return d.year - c.birth_date.year - ((d.month, d.day) < (c.birth_date.month, c.birth_date.day))


def pick(P, r, pred, exclude=()):
    cand = [c for c in P.customers if not c.case and c.idx not in exclude and pred(c)]
    if not cand:
        raise RuntimeError("no customer fits a case")
    return cand[int(r.integers(len(cand)))]


def patch_versions(c, **fields):
    for v in c.versions:
        v.update(fields)


def add_version(c, d, **fields):
    v0 = c.version_at(d)
    nv = dict(v0)
    nv.update(valid_from=d, **fields)
    c.versions = [v for v in c.versions if v["valid_from"] != d] + [nv]
    c.versions.sort(key=lambda v: v["valid_from"])
    return nv


def old_customer(c, before=date(2025, 3, 1)):
    return c.onboarding < before


# --- the fixed case list ---
def fixed_cases():
    """(cid, type, label, queue, showcase, what, selector, builder, rules)"""
    return [
        ("S01", "T1", "crime", 1, "S01", "14 Swish receipts of SEK 4,900 from different senders in 3 days, forwarded the same day by international transfer",
         "young", lambda b: t1_mule(b, 1, intl=True, fixed=4900), {"R2", "R3", "R5"}),
        ("S02", "T1", "crime", 2, "S02", "Swish mule pattern after the switch, forwarded abroad",
         "young", lambda b: t1_mule(b, 2, intl=True, fixed=4900), {"R2", "R3", "R5"}),
        ("S03", "L1", "legitimate", 1, "S03", "Restaurant: three deposit-machine deposits of about SEK 9,500 in 5 days; same pattern in the same month a year earlier",
         "sole_trader", "S03", {"R1"}),
        ("S04", "T4", "crime", 1, "S04", "Fraud proceeds in, then within hours to a new counterparty at a fictional Lithuanian payment institution",
         "adult", lambda b: t4_fast_exit(b, QDAYS[1]["bank"], 85000, 82000), {"R3", "R5"}),
        ("S05", "T3", "crime", 2, "S05", "Dormant company: SEK 1.8m in and out the same day, 'koncernlån'",
         "company", "S05", {"R3", "R4"}),
        ("S06", "L4", "legitimate", 1, "S06", "Student with rent money from parents abroad", "student",
         lambda b: l4_rent(b, 1), {"R3"}),
        ("S07", "T1", "crime", None, "S07", "Second Swish mule pattern four months after an R2 alert; R2 suppressed, no queue alert",
         "young", "S07", set()),
        ("S08", "L2", "legitimate", 1, "S08", "Sports club treasurer; occupation and expected turnover missing", "adult",
         "S08", {"R2"}),
        ("S09", "T2", "crime", 1, "S09", "Cash structuring alert raised 2026-01-05, still open", "adult", "S09", {"R1"}),
        ("S10", "L6", "review needed", 1, "S10", "Declared PEP (a municipal councillor, not a PEP role), no screening hit",
         "adult", "S10", {"R6"}),
        ("S11", "L7", "legitimate", 1, "S11", "Declared not PEP; screening hit on a namesake with a different birth year",
         "adult", "S11", {"R6"}),
        ("S12", "L8", "review needed", 2, "S12", "Declared not PEP; family member of a listed PEP", "adult", "S12", {"R6"}),
        ("C-T1-Q1", "T1", "crime", 1, "", "Swish mule forwarding to domestic accounts", "young",
         lambda b: t1_mule(b, 1, intl=False, n=(3, 3, 6), amt=(4300, 4990)), {"R2", "R3"}),
        ("C-T2B-Q1", "T2b", "crime", 1, "", "Structuring behind a declared cash business; deposits exceed declared turnover",
         "sole_trader", "T2B", {"R1"}),
        ("C-T3-Q1", "T3", "crime", 1, "", "Dormant company reactivated: money in and out the same day", "company", "T3Q1",
         {"R3", "R4"}),
        ("C-L8-Q1", "L8", "review needed", 1, "", "Declared not PEP; family member of a newly listed PEP", "adult", "L8Q1",
         {"R6"}),
        ("C-L1B-Q1", "L1b", "legitimate", 1, "", "Hairdresser with undeclared cash business; stable seasonal deposits",
         "sole_trader", "L1B", {"R1"}),
        ("C-L4B-Q1", "L4b", "legitimate", 1, "", "Salaried customer sells a car through many Swish payments and pays off the car loan",
         "adult", lambda b: l4b_car(b, 1), {"R2", "R3"}),
        ("C-T4-Q2", "T4", "crime", 2, "", "Fast exit to a new counterparty at a fictional Belgian payment institution",
         "adult", lambda b: t4_fast_exit(b, QDAYS[2]["bank"], 120000, 115000, country="BE"), {"R3", "R5"}),
        # crimes that never reach a rule
        ("U-T1", "T1", "crime", None, "", "Slow Swish mule below the R2 count", "young", "UT1", set()),
        ("U-T2", "T2", "crime", None, "", "Cash deposits below the R1 band, small onward transfer", "adult", "UT2", set()),
        ("U-T3", "T3", "crime", None, "", "Pass-through on an active company, out after more than 24 hours", "company",
         "UT3", set()),
        ("U-T4", "T4", "crime", None, "", "Fast exit below the R5 amount", "adult", "UT4", set()),
    ]


FILLER_TYPES = ["L1", "L2", "L3", "L4", "L5", "L4b", "L1b"]


def selector(kind, q_date):
    young = lambda c: c.type == "private" and c.segment in ("student", "salaried") and age_on(c, q_date) < 25 \
        and old_customer(c, q_date - timedelta(days=200))
    adult = lambda c: c.type == "private" and c.segment == "salaried" and 25 <= age_on(c, q_date) < 64 and old_customer(c)
    student = lambda c: c.segment == "student" and age_on(c, q_date) < 25 and old_customer(c)
    sole = lambda c: c.segment == "sole_trader" and old_customer(c)
    company = lambda c: c.segment == "small_company" and old_customer(c)
    pensioner = lambda c: c.segment == "pensioner" and old_customer(c)
    return {"young": young, "adult": adult, "student": student, "sole_trader": sole, "company": company,
            "pensioner": pensioner}[kind]


def make_sole_cash(c, trade, declared_cash):
    c.profile["sole_trade"] = (trade, True)
    c.profile["cash_share"] = max(c.profile.get("cash_share", 0.0), 0.3)
    c.profile["deposit_machine"] = True
    patch_versions(c, occupation=f"sole trader: {trade}", cash_use="yes" if declared_cash else "no")


def special(P, case, b, key):
    """Hand-placed showcases and cases with more than one dated part."""
    c = b.c
    if key == "S03":
        make_sole_cash(c, "restaurant", True)
        # a year earlier, inside the 365 days the analyzer sees (Easter 2025 is 18-21 April)
        l1(b, 1, history=[[date(2025, 4, 11), date(2025, 4, 13), date(2025, 4, 15)]])
        case.history_rules = [(date(2025, 4, 16), {"R1"})]
    elif key == "L1B":
        make_sole_cash(c, "hairdresser", False)
        l1(b, 1, history=[[date(2025, 4, 8), date(2025, 4, 10), date(2025, 4, 12)],
                          [date(2025, 12, 7), date(2025, 12, 9), date(2025, 12, 11)]])
        case.history_rules = [(date(2025, 4, 14), {"R1"}), (date(2025, 12, 12), {"R1"})]
    elif key == "S05":
        b.suppress(date(2025, 9, 1), date(2028, 4, 10), {"all"})
        t3_pass_through(b, QDAYS[2]["bank"], 1800000)
    elif key == "T3Q1":
        b.suppress(date(2025, 4, 1), date(2026, 4, 10), {"all"})
        t3_pass_through(b, QDAYS[1]["bank"], 650000, text_out="aktieägartillskott")
    elif key == "S07":
        # first pattern: R2 alert in December (closed without report), suppressing R2 until June
        senders = b.persons(11)
        amts = b.amounts(11, 3000, 4300, step=10)
        chain = b.persons(2)
        last = swish_in(b, date(2025, 12, 3), senders[:5], amts[:5], before=22 * H)
        b.add(date(2025, 12, 3), "swish", "out", sum(amts[:5]) - 400, cp=chain[0], ref=b.text(V.SWISH_COMMON), after=last + MIN_GAP)
        last = swish_in(b, date(2025, 12, 4), senders[5:], amts[5:], before=22 * H)
        b.add(date(2025, 12, 4), "swish", "out", sum(amts[5:]) - 400, cp=chain[1], ref=b.text(V.SWISH_COMMON), after=last + MIN_GAP)
        case.history_rules = [(date(2025, 12, 5), {"R2"})]
        mule_period(b, date(2025, 11, 1), date(2025, 12, 1))
        t1_mule(b, 1, intl=False, n=(3, 3, 6), amt=(3000, 3850))
    elif key == "S08":
        patch_versions(c, occupation="", expected_turnover=None)
        l2_club(b, 1)
    elif key == "S09":
        t2_structuring(b, [(date(2025, 12, 30), 9400, "cash_deposit"), (date(2026, 1, 2), 9800, "cash_deposit"),
                           (date(2026, 1, 3), 9200, "deposit_machine"), (date(2026, 1, 4), 9600, "deposit_machine")],
                       onward=((date(2025, 10, 15), 4800), (date(2026, 1, 7), 36000)))
    elif key == "T2B":
        make_sole_cash(c, "market stall", True)
        patch_versions(c, expected_turnover=40000)
        b.suppress(date(2026, 3, 1), date(2026, 4, 10), {"cash"})
        days = [date(2026, 3, 10), date(2026, 3, 14), date(2026, 3, 20), date(2026, 3, 24), date(2026, 3, 30),
                date(2026, 4, 4), date(2026, 4, 7), date(2026, 4, 9)]
        t2_structuring(b, [(d, round(float(b.r.uniform(9200, 9950)), -1), "deposit_machine") for d in days],
                       onward=((date(2025, 11, 12), 6500), (date(2026, 4, 9), 45000)))
    elif key in ("S10", "S11", "S12", "L8Q1"):
        q = 2 if key == "S12" else 1
        d = QDAYS[q]["bank"]
        if key == "S10":
            add_version(c, d, pep="yes", pep_role="Municipal councillor (kommunfullmäktige)")
            for v in c.versions:
                if v["valid_from"] > d:
                    v.update(pep="yes", pep_role="Municipal councillor (kommunfullmäktige)")
        else:
            add_version(c, d, pep="no", pep_role="")
            case.post_pep = (key, d)
    elif key == "UT1":
        d0 = date(2027, 10, 12)
        mule_period(b, d0 - timedelta(days=100), d0 - timedelta(days=1))
        senders = b.persons(8)
        amts = b.amounts(8, 2500, 3500, step=10)
        chain = b.persons(3)
        for i, (d, n) in enumerate([(d0, 3), (d0 + timedelta(days=1), 3), (d0 + timedelta(days=2), 2)]):
            k = [0, 3, 6][i]
            last = swish_in(b, d, senders[k:k + n], amts[k:k + n], before=22 * H)
            b.add(d, "swish", "out", sum(amts[k:k + n]) - 300, cp=chain[i], ref=b.text(V.SWISH_COMMON), after=last + MIN_GAP)
    elif key == "UT2":
        deps = [(date(2025, 9, 1), 7600, "cash_deposit"), (date(2025, 9, 3), 7900, "cash_deposit"),
                (date(2025, 9, 6), 7500, "deposit_machine"), (date(2025, 9, 8), 7800, "cash_deposit"),
                (date(2025, 9, 10), 7700, "deposit_machine")]
        t2_structuring(b, deps)
        b.add(date(2025, 9, 11), "international", "out", 25000, cp=b.new_foreign_pi("EE"), ref=b.text(V.INTL_OUT_TEXTS))
    elif key == "UT3":
        d = date(2027, 11, 9)
        t = b.add(d, "domestic_transfer", "in", 450000, cp=b.business(), ref="aktieägartillskott", before=12 * H)
        b.add(d + timedelta(days=1), "domestic_transfer", "out", 440000, cp=b.business(), ref="koncernlån", after=t + 2 * H)
    elif key == "UT4":
        d = date(2025, 11, 18)
        t4_fast_exit(b, d, 28000, 26000)
    else:
        raise KeyError(key)


def special_pep(P, case):
    """After the PEP list exists: list entries the PEP cases need."""
    key, d = case.post_pep
    c = P.customers[case.cust]
    r = rng(f"case/{case.cid}/pep")
    entries = P.pep_list
    if key == "S11":
        e = dict(idx=len(entries), name=c.name, birth_year=c.birth_date.year + int(r.choice([-9, -7, 6, 11])),
                 role="Member of the Riksdag", category="PEP", linked=None, country="SE",
                 valid_from=d - timedelta(days=60), valid_to=None)
        entries.append(e)
    else:
        newly = d - timedelta(days=150)
        pep_name = None
        from population import person_name
        _, pep_name = person_name(r)
        pep = dict(idx=len(entries), name=pep_name, birth_year=c.birth_date.year + int(r.integers(-4, 5)),
                   role=["Member of the Riksdag", "Board member of a state-owned enterprise", "Ambassador"][int(r.integers(3))],
                   category="PEP", linked=None, country="SE", valid_from=newly, valid_to=None)
        entries.append(pep)
        entries.append(dict(idx=len(entries), name=c.name, birth_year=c.birth_date.year, role="spouse or partner of a PEP",
                            category="family member", linked=pep["idx"], country="SE", valid_from=newly, valid_to=None))
        # The KYC record is corrected at the next review after the alert.
        for v in c.versions:
            if v["valid_from"] > d:
                v.update(pep="yes", pep_role="family member of a PEP (spouse or partner)")


def build_case(P, spec, used_rng, q_override=None, filler_type=None, filler_idx=0):
    cid, ctype, label, queue, showcase, what, kind, fn, rules = spec
    q_date = QDATE.get(queue or 1)
    if cid.startswith("U-T") and kind != "company":
        q_date = {"U-T1": date(2027, 10, 12), "U-T2": date(2025, 9, 1), "U-T4": date(2025, 11, 18)}[cid]
    c = pick(P, used_rng, selector(kind, q_date))
    case = Case(cid=cid, ctype=ctype, label=label, queue=queue, showcase=showcase, what=what, cust=c.idx,
                rules=set(rules), never_alerted=queue is None)
    c.case = cid
    b = Builder(P, case)
    if callable(fn):
        fn(b)
    else:
        special(P, case, b, fn)
    return case


FILLER_SPECS = {
    "L1": ("legitimate", "Cash business with a declared cash use; deposit-machine deposits in the R1 band", "sole_trader", {"R1"}),
    "L1b": ("legitimate", "Undeclared cash business; deposits match a stable seasonal pattern", "sole_trader", {"R1"}),
    "L2": ("legitimate", "Club treasurer collecting fees by Swish", "adult", {"R2"}),
    "L3": ("legitimate", "Pensioner receives an inheritance and passes it on to the children", "pensioner", {"R3", "R4"}),
    "L4": ("legitimate", "Student receives rent money from parents abroad and pays the landlord", "student", {"R3"}),
    "L4b": ("legitimate", "Car sold through many Swish payments; car loan paid off", "adult", {"R2", "R3"}),
    "L5": ("legitimate", "Seasonal business waking up in spring", "company", {"R4"}),
}


def build_filler(P, r, ftype, q, n, exclude=()):
    label, what, kind, rules = FILLER_SPECS[ftype]
    cid = f"F-{ftype.upper()}-Q{q}-{n:02d}"
    c = pick(P, r, selector(kind, QDATE[q]), exclude)
    case = Case(cid=cid, ctype=ftype, label=label, queue=q, what=what, cust=c.idx, rules=set(rules))
    c.case = cid
    b = Builder(P, case)
    if ftype == "L1":
        make_sole_cash(c, ["kiosk", "restaurant", "nail salon", "market stall"][n % 4], True)
        l1(b, q)
    elif ftype == "L1b":
        make_sole_cash(c, "hairdresser", False)
        if q == 2:
            l1(b, 2, history=[[date(2027, 12, 5), date(2027, 12, 7), date(2027, 12, 9)]])
            case.history_rules = [(date(2027, 12, 10), {"R1"})]
        else:
            l1(b, 1, history=[[date(2025, 12, 14), date(2025, 12, 16), date(2025, 12, 18)]])
            case.history_rules = [(date(2025, 12, 19), {"R1"})]
    elif ftype == "L2":
        l2_club(b, q)
    elif ftype == "L3":
        l3_inheritance(b, q)
    elif ftype == "L4":
        l4_rent(b, q)
    elif ftype == "L4b":
        l4b_car(b, q)
    elif ftype == "L5":
        trade = ["Trädgård", "Båtservice", "Event"][n % 3]
        import names as N
        c.profile["trade"] = trade
        c.profile["seasonal"] = True
        patch_versions(c, occupation=N.TRADES[trade])
        l5_season(b, q)
    return case


def assign_fixed(P):
    r = rng("cases/select")
    out = []
    for spec in fixed_cases():
        case = build_case(P, spec, r)
        out.append(case)
        if case.cid == "S07":
            # the December pattern is its own ground-truth row: it did reach a rule (R2, history)
            first = [e for e in case.events if local_date(e["ts"]) < date(2026, 1, 1)]
            for e in first:
                e["case"] = "S07a"
            case.events = [e for e in case.events if e["case"] == "S07"]
            out.append(Case(cid="S07a", ctype="T1", label="crime", queue=None, showcase="",
                            what="First Swish mule pattern on the S07 customer; R2 alert closed without report",
                            cust=case.cust, events=first, history_rules=case.history_rules))
            case.history_rules = []
    return out


def assign_fillers(P, counts, exclude=()):
    """counts: {queue: number of extra legitimate look-alikes needed}; exclude: customers that
    already have an alert in a queue batch."""
    r = rng("cases/fillers")
    out = []
    for q, n in counts.items():
        for i in range(n):
            out.append(build_filler(P, r, FILLER_TYPES[(i + (0 if q == 1 else 3)) % len(FILLER_TYPES)], q, i + 1, exclude))
    return out


def finish_pep(P, cases):
    for case in cases:
        if case.post_pep:
            special_pep(P, case)
