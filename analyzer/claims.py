"""Evaluation side: extract the checkable claims from a narrative, mapped to fact names from
facts.csv, so datagen/scoring.py can give each claim a verdict (supported / contradicted /
uncheckable). The extractor sees fact names and kinds, never fact values, and does not judge
correctness. Its own errors count against faithfulness, so read the extracted claims when a
number looks odd."""
from typing import List

from pydantic import BaseModel, Field

import config as K

PROMPT_VERSION = "claims-v2"
EXTRACTOR_MODEL = K.MODEL

SYSTEM = """You extract factual claims from an AML case narrative so that a program can check them against the bank's data. You do not judge whether a claim is true.

Extract every claim about the data: amounts, counts, dates and times, durations, counterparties, banks, countries, references, balances, customer details (age, occupation, declared fields, risk class, relationship length), screening results and earlier alerts. Skip legal statements, opinions, assessments and recommendations.

For each claim, give the exact quote, and map it to the fact name from the list that states the same thing. If no fact name states exactly that, use "none". Use one claim per fact; a sentence can hold several claims.

Map only on an exact match of meaning, including the period and the scope:
- A figure for the last 90 days is not a 30-day fact, a 24-hour limit is not a 7-day window, and a count over a period is not a count of triggering transactions.
- A balance after one particular transaction is not balance.before_trigger_sek or balance.after_trigger_sek, unless it is the balance before the first or after the last triggering transaction.
- Rule definitions and thresholds ("at least 80%", "at least SEK 50,000") are not claims; extract only the values the narrative says were found.
- Counterparty facts are labelled with the counterparty's name; use the facts of the counterparty the sentence names. A counterparty that is not in the list is "none".

value is what the narrative states, normalised: numbers without thousands separators or currency (68600 or 0.97), dates as YYYY-MM-DD, several items joined by ";". For a customer field the narrative says is missing, give an empty value. approx is true when the narrative says "about", "around", "over" or rounds visibly."""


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
    names = "\n".join(f"- {k} ({v})" + (f" [{labels[k]}]" if k in labels else "") for k, v in sorted(fact_kinds.items()))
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
