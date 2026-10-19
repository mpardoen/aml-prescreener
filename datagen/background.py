"""Step 4: background transactions per segment, then one chronological walk per customer that
applies running balances, the overdraft limit and the daily ATM and Swish limits.

An event is a dict: ts (UTC epoch s), acc, channel, dir (in/out), amount (öre), cp (counterparty
idx) or own (own account idx), ref, cur, cur_amount (öre in that currency), atm_area, case.
"""
from datetime import date, timedelta

import numpy as np

import config as C
from calendar_se import (bank_holidays, is_banking_day, local_date, next_banking_day, payday,
                         prev_banking_day, to_epoch, window_dates)
from population import kr
from rng import rng

CHANNELS = ["swish", "card", "cash_deposit", "deposit_machine", "atm", "domestic_transfer", "bankgiro",
            "salary", "autogiro", "international"]
BANKING_DAY_ONLY = {"bankgiro", "international", "cash_deposit", "salary", "autogiro"}
CASH_IN = {"cash_deposit", "deposit_machine"}
EUR_COUNTRIES = {"ES", "DE", "IT", "GR", "PT", "FR", "HR", "LT", "BE", "EE", "FI"}
CUR_OF = {"PL": ("PLN", 2.55), "TR": ("TRY", 0.30), "IQ": ("IQD", 0.0082), "SO": ("USD", 10.20),
          "VN": ("VND", 0.00042), "RO": ("RON", 2.21), "NO": ("NOK", 0.98), "DK": ("DKK", 1.475),
          "TH": ("THB", 0.30), "SE": ("SEK", 1.0)}


# Reference-text vocabulary, shared with the injected cases so that no text marks a case.
CLUBS = ["IK Zirpex", "Qolmafo FF", "Xeltobo BK", "Wyrkemo IF"]
CAR_TEXTS = ["Bil", "Bilen", "Bil", "", "Swish"]
SWISH_COMMON = ["", "", "", "", "", "Tack!", "Tack", "Middag", "Pizza", "Lunch", "Biljetter", "Present", "Hyra", "Mat",
                "Fika", "Bensin", "Lån", "Grattis", "Swish", "Konsert", "Padel", "Blocket"]
# rarer texts: club fees and car sales; about 4% of background Swish messages
SWISH_RARE = ["Träningsavgift", "Medlemsavgift"] + CAR_TEXTS[:2] + [f"Medlemsavgift {c}" for c in CLUBS] +     [f"Avgift {c}" for c in CLUBS]
SWISH_RARE_SHARE = 0.04
CASH_TEXTS = ["Insättning", "Insättning", ""]
TAKINGS_TEXTS = ["Insättning dagskassa", "Insättning dagskassa", "Insättning", "Dagskassa"]
INTL_OUT_TEXTS = ["Own account", "Payment", "Transfer", ""]
TRANSFER_IN_TEXTS = ["", "Lån", "Återbetalning", "Investering", "Bil", "Hyra", "Arvskifte dödsbo"]
TRANSFER_OUT_TEXTS = ["", "Lån", "Återbetalning", "Hyra", "Bil", "Resa", "Arv", "Lösen billån", "Present"]
PARENT_TEXTS = ["For studies", "Rent", "Hyra", ""]


def currency(country):
    """(currency, SEK per unit). Fixed fictional rates; EUR at the manifest rate."""
    if country in EUR_COUNTRIES:
        return "EUR", C.EUR_SEK
    return CUR_OF.get(country, ("EUR", C.EUR_SEK))


def hours(h):
    return int(h * 3600)


def tod(r, ch, lo=None, hi=None):
    """Seconds since local midnight for a transaction on channel ch; optional bounds."""
    lo = 0 if lo is None else lo
    hi = 86399 if hi is None else hi
    for _ in range(200):
        if ch == "card":
            u = r.random()
            h = r.normal(12.3, 1.5) if u < 0.35 else r.normal(17.5, 1.8) if u < 0.8 else r.uniform(8, 22)
            h = min(max(h, 6.5), 23.5)
        elif ch == "swish":
            h = r.uniform(8, 23) if r.random() < 0.5 else min(max(r.normal(19, 2), 7), 23.9)
        elif ch == "atm":
            h = min(max(r.normal(15, 3.5), 7), 23)
        elif ch == "cash_deposit":
            h = r.uniform(10, 15)
        elif ch == "deposit_machine":
            h = min(max(r.normal(17, 3), 7), 22)
        elif ch == "domestic_transfer":
            h = min(max(r.normal(14, 4), 6), 23.5)
        elif ch == "bankgiro":
            h = r.uniform(6.2, 10)
        elif ch in ("salary", "autogiro"):
            h = r.uniform(0.5, 5.5)
        elif ch == "international":
            h = r.uniform(8.5, 16)
        else:
            raise ValueError(ch)
        s = int(h * 3600) + int(r.integers(0, 60))
        if lo <= s <= hi:
            return s
    return int(r.integers(lo, hi + 1))


def ev(d, secs, acc, ch, direction, amount, cp=None, own=None, ref="", cur="", cur_amount=0, atm_area="", case=""):
    return {"ts": to_epoch(d, secs), "acc": acc, "channel": ch, "dir": direction, "amount": int(amount),
            "cp": cp, "own": own, "ref": ref, "cur": cur, "cur_amount": int(cur_amount), "atm_area": atm_area,
            "case": case}


def round_to(x, step):
    return max(step, int(round(x / step)) * step)


SWISH_AMOUNTS = np.array([50, 100, 150, 200, 250, 300, 350, 400, 500, 600, 700, 800, 1000, 1200, 1500, 2000, 2500])
SWISH_W = np.array([8, 14, 8, 12, 8, 10, 4, 6, 9, 3, 2, 3, 4, 1, 2, 1, 0.5])


def swish_amount(r):
    if r.random() < 0.25:
        return kr(round(r.lognormal(np.log(240), 0.8), 0))
    return kr(int(r.choice(SWISH_AMOUNTS, p=SWISH_W / SWISH_W.sum())))


class Gen:
    """Background generator for one customer."""

    def __init__(self, P, c):
        self.P, self.c, self.p = P, c, c.profile
        self.r = rng(f"background/{c.idx}")
        self.out = []
        self.acc_main = c.accounts[0]
        prods = {P.accounts[a].product: a for a in c.accounts}
        self.acc_sav = prods.get("savings account") or prods.get("business savings account")
        self.acc_biz = prods.get("sole trader business account")
        inc = self.p.get("monthly_income", 0)
        self.spend_scale = (max(inc, kr(9000)) / kr(30000)) ** 0.5

    # --- helpers ---
    INITIATED_KINDS = {"everyday", "bankgiro_out", "savings", "transfer", "cash", "business_out", "remit"}

    def silent(self, d, kind):
        """True when a case override suppresses background activity of this kind on day d.
        Overrides: profile['suppress'] = [(first day, last day, kinds)], where kinds may also be
        'initiated' (every customer-initiated kind) or 'all'."""
        for a, b, kinds in self.p.get("suppress", []):
            if a <= d <= b and (kind in kinds or "all" in kinds
                                or ("initiated" in kinds and kind in self.INITIATED_KINDS)):
                return True
        return False

    def active_dates(self):
        out = []
        for w in (0, 1):
            for d in window_dates(w):
                if d >= self.c.onboarding:
                    out.append(d)
        return out

    def add(self, *a, **k):
        self.out.append(ev(*a, **k))

    def trip_days(self):
        """Holiday trips abroad: a set of dates."""
        r, out = self.r, set()
        for y in (2025, 2026, 2027, 2028):
            for m in self.p.get("holiday_months", []):
                if r.random() < 0.6:
                    start = date(y, m, int(r.integers(1, 20)))
                    for i in range(int(r.integers(4, 13))):
                        out.add(start + timedelta(days=i))
        return out

    # --- everyday private activity ---
    def everyday(self, dates, acc):
        r, p, P = self.r, self.p, self.P
        trips = self.trip_days() if p["card_rate"] > 0.1 else set()
        abroad_pool = P.pools["merchants_abroad"]
        merch = p["merchants"]
        mw = np.array([1.0 / (i + 1) ** 0.7 for i in range(len(merch))])
        mw /= mw.sum()
        from names import MERCHANT_KINDS
        median = {k[1]: k[2] for k in MERCHANT_KINDS}
        collections = {d for d in dates if self.c.type == "private" and r.random() < 0.06 / 365}
        for d in dates:
            if self.silent(d, "everyday"):
                continue
            if d in collections:
                self.collection(d, acc)
            wk = d.weekday()
            f = (1.25 if wk in (4, 5) else 0.8 if wk == 6 else 1.0)
            n = r.poisson(p["card_rate"] * f * (1.3 if d.month == 12 else 1.0))
            for _ in range(n):
                if d in trips:
                    cp = int(abroad_pool[int(r.integers(len(abroad_pool)))])
                    cpo = P.cps[cp]
                    amt = kr(round(r.lognormal(np.log(median.get(cpo.category, 300) * 1.2), 0.7), 2))
                    cur, rate = currency(cpo.bank_country)
                    self.add(d, tod(r, "card"), acc, "card", "out", amt, cp=cp, ref=cpo.name, cur=cur,
                             cur_amount=round(amt / rate))
                else:
                    cp = int(merch[int(r.choice(len(merch), p=mw))])
                    cpo = P.cps[cp]
                    amt = kr(round(r.lognormal(np.log(median.get(cpo.category, 300) * self.spend_scale), 0.7), 2))
                    self.add(d, tod(r, "card"), acc, "card", "out", max(amt, 500), cp=cp, ref=cpo.name)
            for _ in range(r.poisson(p["swish_rate"])):
                self.add(d, tod(r, "swish"), acc, "swish", "out", swish_amount(r),
                         cp=int(p["friends"][int(r.integers(len(p["friends"])))]), ref=self.swish_msg())
            for _ in range(r.poisson(p["swish_rate"] * 0.6)):
                self.add(d, tod(r, "swish"), acc, "swish", "in", swish_amount(r),
                         cp=int(p["friends"][int(r.integers(len(p["friends"])))]), ref=self.swish_msg())
            if r.random() < p["atm_rate"] and d not in trips:
                amt = kr(round_to(r.lognormal(np.log(900 if self.c.segment == "pensioner" else 600), 0.6), 100))
                area = p["home_postal"] if r.random() < 0.8 else self.P.customers[int(r.integers(len(self.P.customers)))].postal_area
                self.add(d, tod(r, "atm"), acc, "atm", "out", min(amt, kr(5000)), ref="Uttag", atm_area=area)

    def collection(self, d, acc):
        """Background noise for R2: a whip-round, a party or a Blocket sale with many small Swish."""
        r = self.r
        pool = self.P.pools["persons"]
        senders = list(self.p["friends"]) + [int(x) for x in r.choice(pool, size=8, replace=False)]
        n = int(r.integers(6, 14))
        msg = ["Present", "Fest", "Resa", "Blocket", "Insamling", "Biljetter"][int(r.integers(6))]
        for i in range(n):
            day = d + timedelta(days=int(r.integers(0, 2)))
            self.add(day, tod(r, "swish"), acc, "swish", "in", kr(round_to(r.uniform(100, 700), 50)),
                     cp=int(senders[int(r.integers(len(senders)))]), ref=msg)

    def swish_msg(self):
        pool = SWISH_RARE if self.r.random() < SWISH_RARE_SHARE else SWISH_COMMON
        return pool[int(self.r.integers(len(pool)))]

    def pick(self, choices):
        return choices[int(self.r.integers(len(choices)))]

    # --- monthly flows ---
    def months(self, dates):
        seen = []
        for d in dates:
            if (d.year, d.month) not in seen:
                seen.append((d.year, d.month))
        return seen

    def in_dates(self, d, dates_set):
        return d in dates_set

    def bills(self, dates, acc):
        r, p = self.r, self.p
        ds = set(dates)
        inc = p.get("monthly_income", 0)
        amounts = {}
        for cat, cp in p.get("billers", {}).items():
            if cat == "rent":
                a = min(kr(r.uniform(5500, 13000)) if self.c.segment != "student" else kr(r.uniform(3500, 6500)),
                        int(0.38 * max(inc, kr(9000))))
            elif cat == "loan":
                a = kr(r.uniform(1500, 6000))
            elif cat == "insurance":
                a = kr(r.uniform(200, 900))
            else:
                a = kr(r.uniform(400, 1500))
            amounts[cat] = a
        via_bankgiro = {cat for cat in amounts if r.random() < 0.25}
        for y, m in self.months(dates):
            for cat, cp in p.get("billers", {}).items():
                base = amounts[cat]
                if cat == "utilities":
                    base = int(base * (1.5 if m in (12, 1, 2) else 0.8 if m in (6, 7, 8) else 1.0))
                if cat in via_bankgiro:
                    d = next_banking_day(date(y, m, int(r.integers(18, 28))))
                    if d in ds and not self.silent(d, "bankgiro_out"):
                        self.add(d, tod(r, "bankgiro"), acc, "bankgiro", "out", base, cp=cp, ref=f"OCR {int(r.integers(10**9, 10**10))}")
                else:
                    day = 28 if cat != "rent" else 27
                    d = prev_banking_day(date(y, m, day))
                    if d in ds and not self.silent(d, "autogiro"):
                        self.add(d, tod(r, "autogiro"), acc, "autogiro", "out", base, cp=cp, ref=self.P.cps[cp].name)
            if "mobile" in p:
                d = prev_banking_day(date(y, m, 28))
                if d in ds:
                    self.add(d, tod(r, "autogiro"), acc, "autogiro", "out", kr(r.choice([199, 249, 299, 349])),
                             cp=p["mobile"], ref=self.P.cps[p["mobile"]].name)

    def income_private(self, dates, acc):
        r, p, seg = self.r, self.p, self.c.segment
        ds = set(dates)
        pools = self.P.pools
        for y, m in self.months(dates):
            pd_ = payday(y, m)
            if pd_ not in ds or self.silent(pd_, "income"):
                continue
            if seg == "salaried":
                amt = int(p["monthly_income"] * r.uniform(0.97, 1.03) * (1.12 if m == 6 else 1.0))
                self.add(pd_, tod(r, "salary"), acc, "salary", "in", amt, cp=p["employer"], ref="LÖN")
            elif seg == "pensioner":
                self.add(pd_, tod(r, "salary"), acc, "salary", "in", p["monthly_income"], cp=pools["pension"], ref="PENSION")
            elif seg == "student":
                if m not in (7,):
                    amt = p["monthly_income"] if m not in (6, 8) else p["monthly_income"] // 2
                    self.add(pd_, tod(r, "salary"), acc, "salary", "in", amt, cp=pools["student_aid"], ref="STUDIEMEDEL")
                if p.get("part_time"):
                    self.add(pd_, tod(r, "salary"), acc, "salary", "in", int(p["part_time"] * r.uniform(0.6, 1.4)),
                             cp=p["employer"], ref="LÖN")
                if p.get("parents_abroad") and r.random() < 0.45:
                    d = next_banking_day(date(y, m, int(r.integers(1, 20))))
                    if d in ds:
                        cpo = self.P.cps[p["parents_abroad"]]
                        cur, rate = currency(cpo.bank_country)
                        amt = int(p["parents_amount"] * r.uniform(0.7, 1.5))
                        self.add(d, tod(r, "international"), acc, "international", "in", amt, cp=p["parents_abroad"],
                                 ref=self.pick(PARENT_TEXTS), cur=cur, cur_amount=round(amt / rate))
                if p.get("parents_domestic") and r.random() < 0.6:
                    d = date(y, m, int(r.integers(1, 28)))
                    if d in ds:
                        self.add(d, tod(r, "swish"), acc, "swish", "in", kr(round_to(p["parents_amount"] / 100 * r.uniform(0.5, 1.5), 100)),
                                 cp=p["parents_domestic"], ref=["Mat", "", "Kram", "Hyra"][int(r.integers(4))])
            elif seg == "low_activity" and p["monthly_income"]:
                self.add(pd_, tod(r, "salary"), acc, "salary", "in", p["monthly_income"], cp=pools["pension"]
                         if self.c.birth_date.year < 1960 else int(r.choice(pools["employers"])), ref="UTBETALNING")
            # savings and remittances follow the income
            if self.acc_sav is not None and p.get("savings_share", 0) > 0 and not self.silent(pd_, "savings"):
                amt = round_to(p["monthly_income"] * p["savings_share"], kr(100))
                d = pd_ + timedelta(days=int(r.integers(0, 3)))
                if d in ds:
                    self.add(d, tod(r, "domestic_transfer"), acc, "domestic_transfer", "out", amt, own=self.acc_sav, ref="Sparande")
            if p.get("remit_to") and r.random() < 0.8:
                d = next_banking_day(pd_ + timedelta(days=int(r.integers(0, 6))))
                if d in ds and not self.silent(d, "remit"):
                    cpo = self.P.cps[p["remit_to"]]
                    cur, rate = currency(cpo.bank_country)
                    amt = int(p["remit_amount"] * r.uniform(0.8, 1.3))
                    self.add(d, tod(r, "international"), acc, "international", "out", amt, cp=p["remit_to"],
                             ref="Family support", cur=cur, cur_amount=round(amt / rate))
        if p.get("own_pi"):
            cpo = self.P.cps[p["own_pi"]]
            cur, rate = currency(cpo.bank_country)
            for d in dates:
                if is_banking_day(d) and r.random() < 0.02 and not self.silent(d, "transfer"):
                    amt = kr(round_to(r.lognormal(np.log(1500), 0.7), 100))
                    self.add(d, tod(r, "international"), acc, "international", "out", amt, cp=p["own_pi"],
                             ref=self.pick(INTL_OUT_TEXTS), cur=cur, cur_amount=round(amt / rate))
        # occasional one-offs: transfers to persons, larger purchases, savings withdrawals
        for d in dates:
            if self.silent(d, "transfer"):
                continue
            if r.random() < 0.012 * (1 if seg != "low_activity" else 0.2):
                cp = int(r.choice(pools["persons"]))
                amt = kr(round_to(r.lognormal(np.log(3000), 0.9), 100))
                self.add(d, tod(r, "domestic_transfer"), acc, "domestic_transfer", "out", amt, cp=cp,
                         ref=self.pick(TRANSFER_OUT_TEXTS))
            if r.random() < 0.006 * (1 if seg != "low_activity" else 0.3):
                cp = int(r.choice(pools["persons"]))
                amt = kr(round_to(r.lognormal(np.log(3500), 1.0), 100))
                self.add(d, tod(r, "domestic_transfer"), acc, "domestic_transfer", "in", amt, cp=cp,
                         ref=self.pick(TRANSFER_IN_TEXTS))
            if r.random() < 0.003 and seg in ("pensioner", "salaried", "student"):
                ch = "deposit_machine" if r.random() < 0.5 else "cash_deposit"
                if ch == "deposit_machine" or is_banking_day(d):
                    amt = kr(round_to(r.lognormal(np.log(2000), 0.8), 100))
                    self.add(d, tod(r, ch), acc, ch, "in", amt, ref=self.pick(CASH_TEXTS))
            if r.random() < 0.004 and seg in ("salaried", "pensioner"):
                cp = int(r.choice(pools["businesses"]))  # one-off large purchase from a new counterparty
                amt = kr(round(r.lognormal(np.log(15000), 0.7), 2))
                self.add(d, tod(r, "card"), acc, "card", "out", amt, cp=cp, ref=self.P.cps[cp].name)
            if self.acc_sav is not None and r.random() < 0.006:
                amt = kr(round_to(r.lognormal(np.log(5000), 0.8), 500))
                self.add(d, tod(r, "domestic_transfer"), self.acc_sav, "domestic_transfer", "out", amt, own=acc, ref="Överföring")

    # --- businesses ---
    def business(self, dates, acc, sole=False):
        r, p, P = self.r, self.p, self.P
        ds = set(dates)
        pools = P.pools
        rev = p["monthly_income"]
        cash_share = p.get("cash_share", 0.0)
        seasonal = p.get("seasonal", False)
        n_emp = 0 if sole else max(0, min(len(p["employees"]), int(rev * 0.30 / p["salary_each"])))
        bdays_by_month = {}
        for d in dates:
            if is_banking_day(d):
                bdays_by_month.setdefault((d.year, d.month), []).append(d)
        for (y, m) in self.months(dates):
            season = (1.6 if m in (4, 5, 6, 7, 8, 9) else 0.35) if seasonal else (0.85 if m == 7 else 1.0)
            month_rev = rev * season * r.uniform(0.85, 1.15)
            bd = bdays_by_month.get((y, m), [])
            if not bd:
                continue
            # invoices paid by clients via bankgiro
            noncash = month_rev * (1 - cash_share)
            card_part = noncash * (0.6 if cash_share > 0 else 0.0)
            inv_part = noncash - card_part
            n_inv = max(1, r.poisson(max(1.0, len(p["clients"]) * 0.7)))
            for _ in range(n_inv):
                d = bd[int(r.integers(len(bd)))]
                if self.silent(d, "business_in"):
                    continue
                amt = kr(round(inv_part / 100 / n_inv * r.lognormal(0, 0.35), 2))
                self.add(d, tod(r, "bankgiro"), acc, "bankgiro", "in", amt, cp=int(r.choice(p["clients"])),
                         ref=f"Faktura {int(r.integers(1000, 99999))}")
            if card_part > 0:  # card terminal settlements, weekly
                for d in bd[::5]:
                    if self.silent(d, "business_in"):
                        continue
                    self.add(d, tod(r, "bankgiro"), acc, "domestic_transfer", "in", int(card_part / max(1, len(bd[::5])) * r.uniform(0.8, 1.2)),
                             cp=pools["acquirer"], ref="Kortinlösen avräkning")
            if cash_share > 0:  # cash takings deposited about weekly, in varying amounts
                n_dep = r.poisson(4.5)
                cash = month_rev * cash_share
                for _ in range(n_dep):
                    machine = p.get("deposit_machine", False)
                    ch = "deposit_machine" if machine else "cash_deposit"
                    pool_days = [d for d in dates if d.year == y and d.month == m] if machine else bd
                    d = pool_days[int(r.integers(len(pool_days)))]
                    if self.silent(d, "cash"):
                        continue
                    amt = kr(round_to(cash / 100 / max(1, n_dep) * r.lognormal(0, 0.45), 50))
                    self.add(d, tod(r, ch), acc, ch, "in", amt, ref=self.pick(TAKINGS_TEXTS))
            # suppliers
            for _ in range(r.poisson(3 if sole else 6)):
                d = bd[int(r.integers(len(bd)))]
                if self.silent(d, "business_out"):
                    continue
                amt = kr(round(month_rev * 0.35 / 100 / (3 if sole else 6) * r.lognormal(0, 0.5), 2))
                self.add(d, tod(r, "bankgiro"), acc, "bankgiro", "out", amt, cp=int(r.choice(p["suppliers"])),
                         ref=f"OCR {int(r.integers(10**9, 10**10))}")
            if p.get("foreign_supplier") and r.random() < 0.5:
                d = bd[int(r.integers(len(bd)))]
                if not self.silent(d, "business_out"):
                    cpo = P.cps[p["foreign_supplier"]]
                    cur, rate = currency(cpo.bank_country)
                    amt = kr(round(month_rev * 0.15 / 100 * r.uniform(0.6, 1.4), 2))
                    self.add(d, tod(r, "international"), acc, "international", "out", amt, cp=p["foreign_supplier"],
                             ref=f"Invoice {int(r.integers(100, 9999))}", cur=cur, cur_amount=round(amt / rate))
            # payroll on payday, tax on the 12th
            pd_ = payday(y, m)
            if pd_ in ds and not self.silent(pd_, "business_out"):
                for e in p.get("employees", [])[:n_emp]:
                    self.add(pd_, tod(r, "salary"), acc, "salary", "out", int(p["salary_each"] * r.uniform(0.98, 1.02)), cp=int(e), ref="Lön")
            td = next_banking_day(date(y, m, 12))
            if td in ds and not self.silent(td, "business_out"):
                tax = kr(round(month_rev * 0.12 / 100 + n_emp * p.get("salary_each", 0) * 0.45 / 100, 0))
                self.add(td, tod(r, "bankgiro"), acc, "bankgiro", "out", tax, cp=pools["tax"], ref="Skatt")
            if sole and self.acc_main != acc and pd_ in ds and not self.silent(pd_, "business_out"):  # owner's draw
                draw = round_to(month_rev * r.uniform(0.25, 0.4), kr(500))
                self.add(pd_, tod(r, "domestic_transfer"), acc, "domestic_transfer", "out", draw, own=self.acc_main, ref="Eget uttag")
            if p.get("group_company") and r.random() < 0.35:
                d = bd[int(r.integers(len(bd)))]
                if not self.silent(d, "business_out"):
                    amt = kr(round_to(r.uniform(40000, 350000), 1000))
                    direction = "in" if r.random() < 0.5 else "out"
                    txt = ["koncernlån", "aktieägartillskott", "Koncernlån amortering", "koncernlån"][int(r.integers(4))]
                    self.add(d, tod(r, "domestic_transfer"), acc, "domestic_transfer", direction, amt, cp=p["group_company"], ref=txt)
        # company card purchases
        merch = p["merchants"]
        for d in dates:
            if self.silent(d, "everyday"):
                continue
            for _ in range(r.poisson(p["card_rate"] * (0.4 if sole else 1.0))):
                cp = int(merch[int(r.integers(len(merch)))])
                amt = kr(round(r.lognormal(np.log(700), 0.8), 2))
                self.add(d, tod(r, "card"), acc, "card", "out", amt, cp=cp, ref=P.cps[cp].name)

    def low_activity(self, dates, acc):
        r, p = self.r, self.p
        stop = None
        if p.get("dormant_after"):
            stop = dates[int(r.integers(0, len(dates)))] if dates else None
        act = [d for d in dates if stop is None or d < stop]
        saved = (p["card_rate"], p["swish_rate"], p["atm_rate"])
        p["card_rate"], p["swish_rate"], p["atm_rate"] = (p["activity"], p["activity"] * 0.3, p["activity"] * 0.2)
        self.everyday(act, acc)
        p["card_rate"], p["swish_rate"], p["atm_rate"] = saved
        p["dormant_from"] = stop

    def run(self):
        c, p = self.c, self.p
        dates = self.active_dates()
        if c.segment == "small_company":
            self.business(dates, self.acc_main)
        elif c.segment == "sole_trader":
            self.everyday(dates, self.acc_main)
            self.bills(dates, self.acc_main)
            self.business(dates, self.acc_biz, sole=True)
        elif c.segment == "low_activity":
            self.low_activity(dates, self.acc_main)
            self.income_private(dates, self.acc_main)
            self.bills([d for d in dates if p.get("dormant_from") is None or d < p["dormant_from"]], self.acc_main)
        else:
            self.everyday(dates, self.acc_main)
            self.bills(dates, self.acc_main)
            self.income_private(dates, self.acc_main)
        return self.out


# --- the walk ---
def walk(P, c, events, errors):
    """Apply balances and limits in time order. Background outflows that would break a limit are
    dropped (declined card, failed debit); an injected outflow that would break one is an error.
    Own-account transfers become two rows. Returns the final events with 'balance' set."""
    bal = {a: P.accounts[a].opening_balance for a in c.accounts}
    od = {a: P.accounts[a].overdraft for a in c.accounts}
    # a window's end cuts everything after it
    ends = [(to_epoch(s.date(), 0), to_epoch(e.date(), e.hour * 3600)) for s, e in C.WINDOWS]
    keep = [e for e in events if any(a <= e["ts"] < b for a, b in ends)]
    keep.sort(key=lambda e: (e["ts"], 0 if e["dir"] == "in" else 1))
    atm_day, swish_day = {}, {}
    out = []
    for e in keep:
        d = local_date(e["ts"])
        a = e["acc"]
        if e["dir"] == "out":
            amt = e["amount"]
            limit_hit = False
            if e["channel"] == "atm" and atm_day.get(d, 0) + amt > C.ATM_DAILY_LIMIT * 100:
                limit_hit = True
            if e["channel"] == "swish" and swish_day.get(d, 0) + amt > C.SWISH_DAILY_LIMIT * 100:
                limit_hit = True
            if bal[a] - amt < -od[a]:
                limit_hit = True
            if limit_hit:
                if e["case"] and not e.get("soft"):
                    errors.append(f"customer {c.idx}: injected {e['channel']} out of {amt / 100:.2f} on {d} breaks a limit "
                                  f"(case {e['case']}, balance {bal[a] / 100:.2f})")
                else:
                    continue
            bal[a] -= amt
            if e["channel"] == "atm":
                atm_day[d] = atm_day.get(d, 0) + amt
            if e["channel"] == "swish":
                swish_day[d] = swish_day.get(d, 0) + amt
            e["balance"] = bal[a]
            out.append(e)
            if e["own"] is not None:
                b = e["own"]
                bal[b] += amt
                out.append(dict(e, acc=b, dir="in", own=a, balance=bal[b]))
        else:
            bal[a] += e["amount"]
            e["balance"] = bal[a]
            out.append(e)
    return out


def generate(P, injected=None, only=None):
    """Background (plus injected events per customer) for every customer, or only those in `only`.
    Returns {cust: events} and a list of errors."""
    injected = injected or {}
    res, errors = {}, []
    for c in P.customers:
        if only is not None and c.idx not in only:
            continue
        evs = Gen(P, c).run() + [dict(e) for e in injected.get(c.idx, [])]
        res[c.idx] = walk(P, c, evs, errors)
    return res, errors


def check(P, txs, calibration):
    """Spec step 4 checks: overdraft, ATM and Swish limits, channel mix within calibration bands
    (checked on alerted customers in rules.check_calibration, since SynthAML covers alerted
    customers only)."""
    errors = []
    for cust, evs in txs.items():
        atm, sw = {}, {}
        for e in evs:
            a = P.accounts[e["acc"]]
            if e["balance"] < -a.overdraft:
                errors.append(f"account {a.idx}: balance {e['balance'] / 100:.2f} below overdraft limit")
            if e["dir"] == "out":
                d = local_date(e["ts"])
                if e["channel"] == "atm":
                    atm[d] = atm.get(d, 0) + e["amount"]
                if e["channel"] == "swish":
                    sw[d] = sw.get(d, 0) + e["amount"]
            if e["channel"] in BANKING_DAY_ONLY and not is_banking_day(local_date(e["ts"])):
                errors.append(f"customer {cust}: {e['channel']} on a non-banking day {local_date(e['ts'])}")
            if e["channel"] == "swish" and P.cps[e["cp"]].bank_country != "SE" if e["cp"] is not None else False:
                errors.append(f"customer {cust}: Swish with a foreign party")
        if any(v > C.ATM_DAILY_LIMIT * 100 for v in atm.values()):
            errors.append(f"customer {cust}: ATM daily limit broken")
        if any(v > C.SWISH_DAILY_LIMIT * 100 for v in sw.values()):
            errors.append(f"customer {cust}: Swish daily limit broken")
    return errors
