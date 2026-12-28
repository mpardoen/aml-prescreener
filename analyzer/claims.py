"""Evaluation side: extract the checkable claims from a narrative, mapped to fact names from
facts.csv, so datagen/scoring.py can give each claim a verdict (supported / contradicted /
uncheckable). The extractor sees fact names and kinds, never fact values, and does not judge
correctness. Its own errors count against faithfulness, so read the extracted claims when a
number looks odd."""
from typing import List

from pydantic import BaseModel, Field

import config as K

PROMPT_VERSION = "claims-v3"
EXTRACTOR_MODEL = K.MODEL

SYSTEM = """You extract factual claims from an AML case narrative so that a program can check them against the bank's data. You do not judge whether a claim is true.

Extract every claim about the data: amounts, counts, dates and times, durations, counterparties, banks, countries, references, balances, customer details (age, occupation, declared fields, risk class, relationship length), screening results and earlier alerts. Skip legal statements, opinions, assessments and recommendations.

For each claim, give the exact quote, and map it to the fact name from the list that states the same thing. If no fact name states exactly that, use "none". Use one claim per fact; a sentence can hold several claims.

Map only on an exact match of meaning, including the period and the scope. A short description after some fact names says what the fact covers; read it. When the narrative gives a figure for only part of the alert's transactions (the cluster it calls the pattern) and the fact covers all of them, use "none":
- A figure for the last 90 days is not a 30-day fact, a 24-hour limit is not a 7-day window, and a count over a period is not a count of triggering transactions.
- A balance after one particular transaction is not balance.before_trigger_sek or balance.after_trigger_sek, unless it is the balance before the first or after the last triggering transaction.
- Rule definitions and thresholds ("at least 80%", "at least SEK 50,000") are not claims; extract only the values the narrative says were found.
- Counterparty facts are labelled with the counterparty's name; use the facts of the counterparty the sentence names. A counterparty that is not in the list is "none".

value is what the narrative states, normalised: numbers without thousands separators or currency (68600 or 0.97), dates as YYYY-MM-DD, several items joined by ";". For a customer field the narrative says is missing, give an empty value. approx is true when the narrative says "about", "around", "over" or rounds visibly."""


# One-line descriptions shown next to the fact names that are easy to misread (claims-v3). They
# state what a fact covers, never a value. Task C1 (docs/results/claim-audit.md) shows where claims-v2
# went wrong: the scope of the trigger.* facts, the balance before the first transaction, yes/no
# fields given as empty, turnover ratios.
ALERT_SCOPE = "over ALL transactions attached to the alert, both directions, also ones the narrative does not call part of the pattern"
DESCRIPTIONS = {
    "trigger.count": "number of transactions attached to the alert, " + ALERT_SCOPE,
    "trigger.in_count": "number of incoming transactions " + ALERT_SCOPE,
    "trigger.out_count": "number of outgoing transactions " + ALERT_SCOPE,
    "trigger.in_sum_sek": "sum of incoming transactions " + ALERT_SCOPE,
    "trigger.out_sum_sek": "sum of outgoing transactions " + ALERT_SCOPE,
    "trigger.min_amount_sek": "smallest single amount " + ALERT_SCOPE,
    "trigger.max_amount_sek": "largest single amount " + ALERT_SCOPE,
    "trigger.first_timestamp": "earliest time " + ALERT_SCOPE,
    "trigger.last_timestamp": "latest time " + ALERT_SCOPE,
    "trigger.first_date": "earliest date " + ALERT_SCOPE,
    "trigger.last_date": "latest date " + ALERT_SCOPE,
    "trigger.earliest_hour": "earliest hour of the day " + ALERT_SCOPE,
    "trigger.latest_hour": "latest hour of the day " + ALERT_SCOPE,
    "trigger.days_spanned": "calendar days from the first to the last attached transaction, counted inclusive (one day = 1, a gap of four days = 5)",
    "trigger.distinct_senders": "distinct counterparties among the incoming transactions " + ALERT_SCOPE,
    "trigger.distinct_receivers": "distinct counterparties among the outgoing transactions " + ALERT_SCOPE,
    "trigger.distinct_counterparties": "distinct counterparties " + ALERT_SCOPE,
    "trigger.channels": "set of channels, written like deposit_machine, cash_deposit, swish",
    "trigger.reference_texts": "set of reference texts of the attached transactions, as written in the data",
    "balance.before_trigger_sek": "balance on the account before the FIRST attached transaction (not the balance after the first deposit)",
    "balance.after_trigger_sek": "balance after the LAST attached transaction",
    "customer.declared_cash_use": "value is yes or no; give no when the narrative says none or no cash use declared",
    "customer.declared_pep": "value is yes or no; give no when the narrative says no PEP declaration",
    "customer.empty_fields": "REQUIRED fields that are empty; an optional field such as declared_pep_role does not count",
    "turnover.in_30d_vs_declared": "inflow only (not in plus out) in the last 30 days divided by the declared monthly turnover; 1.22 means 122%, so 22 percent above is 1.22; do not map a figure for in plus out",
    "turnover.in_30d_sek": "inflow in the 30 days before the alert, the attached transactions included",
    "turnover.out_30d_sek": "outflow in the 30 days before the alert, the attached transactions included",
    "cash.atm_withdrawals_30d": "number of ATM withdrawals in the last 30 days (a 90-day figure is not this fact)",
    "negative.household_bills_90d": "number of rent, utility and insurance type payments in the last 90 days (not all autogiro payments)",
    "prev_year_month.window": "the month a year before the alert, as YYYY-MM; give the month as the narrative writes it",
    "screening.best_matched_on": "what the best screening hit matched on, as written in the data (for example name + birth year)",
    "alert.raised_at": "when the alert was raised, not when the activity happened",
}
SUFFIX_DESCRIPTIONS = {
    ".first_seen": "date the bank first saw the counterparty, not the date of the earliest earlier transaction with it",
}


def describe(name):
    if name in DESCRIPTIONS:
        return DESCRIPTIONS[name]
    for suffix, text in SUFFIX_DESCRIPTIONS.items():
        if name.startswith("counterparty.") and name.endswith(suffix):
            return text
    return None


class Claim(BaseModel):
    quote: str
    fact: str = Field(description='A fact name from the list, or "none"')
    value: str
    approx: bool


class Claims(BaseModel):
    claims: List[Claim]


def extract(client, narrative, fact_kinds, labels=None):
    """fact_kinds: fact name -> kind; labels: fact name -> label shown with it (counterparty names)."""
    labels = labels or {}
    names = "\n".join(f"- {k} ({v})" + (f" [{labels[k]}]" if k in labels else "")
                      + (f" - {describe(k)}" if describe(k) else "") for k, v in sorted(fact_kinds.items()))
    msg = f"# Fact names (kind)\n{names}\n\n# Narrative\n{narrative}"
    resp = client.messages.parse(
        model=EXTRACTOR_MODEL,
        max_tokens=K.MAX_TOKENS,
        system=SYSTEM,
        output_config={"effort": K.EFFORT},
        messages=[{"role": "user", "content": msg}],
        output_format=Claims,
    )
    if resp.stop_reason != "end_turn" or resp.parsed_output is None:
        raise RuntimeError(f"claim extraction failed (stop_reason {resp.stop_reason})")
    return [c.model_dump() for c in resp.parsed_output.claims], {"request_id": resp._request_id,
                                                                 "usage": resp.usage.to_dict()}
