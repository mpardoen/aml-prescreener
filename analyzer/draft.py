"""Draft the investigator narrative for one alert with a small Claude model (structured output).

The model sees the evidence pack and the legal sources in force on the alert's date, each with a
short id. It may cite only those ids, so every citation resolves to a provision and a version
deterministically; whether it is the right provision is scored against showcase.csv.
"""
from typing import List, Literal

import anthropic
from pydantic import BaseModel, Field

import config as K

PROMPT_VERSION = "draft-v4"

# The model never closes or decides an alert: it recommends, and the investigator decides. AMLR
# Art. 76(5) requires meaningful human intervention for decisions on the relationship, transactions
# and the extent of due diligence; FI criticised automatic closing (SEB order 2020, p. 9).
SYSTEM = """You are an AML analyst assistant at Fiktivbanken AB, a Swedish bank. For one transaction-monitoring alert you prepare the case for the human investigator. The investigator decides and closes the alert; you never do. You give a recommendation, the evidence for and against it, and examples from the data, so the investigator can decide quickly and record why.

Work only from the evidence and the legal sources in the message.
- State facts exactly as the evidence gives them: amounts in SEK with their decimals, dates, times, counts, names. If you round, say "about".
- Do not invent anything the evidence does not show: no transactions, counterparties, devices, IP addresses, contacts with the customer, or customer details. When a customer field is empty, say that it is missing.
- Keep facts and your assessment apart.
- Weigh the alert against what the bank knows. A deviation from the declared profile is a reason to look, not by itself a reason to suspect money laundering. Look for what explains the pattern: the declared occupation or business, the reference texts, the same pattern in the same month a year earlier, earlier alerts on the customer and how they ended, the counterparties' history with the customer. Look equally for what does not fit: many new counterparties, funds leaving soon after they arrive, transfers abroad to new counterparties, cash withdrawals that empty the account, no everyday spending.
- Legal ground: cite only sources from the list, by their id (L1, L2, ...). Cite the provisions that oblige the bank to act on this alert on its date, such as examining the alert, reporting a suspicion, keeping the record of the assessment, refraining from a transaction, PEP measures or updating customer knowledge. Cite a supervisory decision (kind decision) only when this alert itself shows the shortcoming the decision dealt with, for example an alert that has been open for months (see "Open for" in the evidence) and a decision on alerts left unhandled without prioritisation or time frames. Do not cite decisions for general duties such as monitoring, which the provisions already cover. A source being listed is not a reason to cite it.

The narrative is 150 to 350 words of plain English with these headings on their own lines: Trigger, Customer, Pattern, Assessment, Recommended action. The narrative never says the alert is closed or decided; for an explained alert, Recommended action says what the investigator should confirm before closing it.

recommendation is one of:
- escalate: there are reasonable grounds to suspect money laundering; the investigator should consider a report to the financial intelligence unit.
- explained: the pattern is explained by what the bank knows about the customer and nothing in the evidence points the other way; the investigator can close the alert after confirming the points listed. A declared profile that the activity has outgrown does not stop an alert from being explained; note it in profile_update.
- kyc_review: no sign of money laundering, but the alert cannot be assessed until the customer's status is established or a required customer field is filled in (kyc_action is true).
risk_score is 0 to 100, how urgently a human should look at this alert.
points_for_explanation and points_against_explanation: short items, each with a concrete example from the evidence (an amount, date, counterparty or record field). Either list can be empty.
checks_before_closing: what the investigator should confirm before closing; empty when you recommend escalate.
kyc_action is true only when the customer's status must be established (for example a PEP declaration that conflicts with the screening result) or a required customer field is empty; say which in kyc_action_detail. It is not for a declared turnover or purpose that the activity has outgrown, and a review date alone is not a reason.
profile_update is true when the declared profile (expected turnover, purpose, occupation) is out of date compared with the activity, so it should be updated at the next review; say what in profile_update_detail. It does not by itself change the recommendation."""


class Citation(BaseModel):
    source_id: str = Field(description="Id of a listed legal source, e.g. L3")
    supports: str = Field(description="What in the narrative this source is the legal ground for")


class Point(BaseModel):
    point: str
    example: str = Field(description="A concrete example from the evidence")


class Draft(BaseModel):
    recommendation: Literal["escalate", "explained", "kyc_review"]
    risk_score: int
    narrative: str
    points_for_explanation: List[Point]
    points_against_explanation: List[Point]
    checks_before_closing: List[str]
    citations: List[Citation]
    kyc_action: bool
    kyc_action_detail: str
    profile_update: bool
    profile_update_detail: str
    open_questions: List[str]


_summaries = None


def source_text(c):
    """The text shown for a source: its cached summary (summarize.py), or with SOURCE_TEXT
    "excerpt" the first EXCERPT_CHARS of the passage. A source without a summary is shown in full."""
    global _summaries
    if K.SOURCE_TEXT == "excerpt":
        return c["text"][:K.EXCERPT_CHARS], "excerpt"
    if _summaries is None:
        import summarize
        _summaries = summarize.load()
    s = _summaries.get(f"{c['doc']}|{c['ref']}|{c['version']}")
    if not s or len(c["text"]) <= 1.3 * len(s):  # the passage itself when it is about as short
        return c["text"], "full text"
    return s, "summary"


def sources_block(cands, date):
    out = [f"# Legal sources in force on {date}",
           "Each source is shown as a summary of the passage unless marked otherwise."]
    for c in cands:
        span = f"{c['valid_from']}..{c['valid_to'] or 'open'}"
        text, form = source_text(c)
        out.append(f"\n[{c['id']}] {c['doc']} {c['ref']} (version {c['version']}, in force {span}; {c['kind']}, {c['lang']}"
                   + ("" if form == "summary" else f"; {form}") + ")")
        out.append(text)
    return "\n".join(out)


class RefusalError(RuntimeError):
    pass


def draft(client, evidence, cands, date):
    msg = evidence + "\n\n" + sources_block(cands, date) + "\n\nDraft the case narrative for this alert."
    resp = client.messages.parse(
        model=K.MODEL,
        max_tokens=K.MAX_TOKENS,
        system=SYSTEM,
        output_config={"effort": K.EFFORT},
        messages=[{"role": "user", "content": msg}],
        output_format=Draft,
    )
    if resp.stop_reason == "refusal":
        raise RefusalError(f"refused: {resp.stop_details}")
    if resp.stop_reason == "max_tokens" or resp.parsed_output is None:
        raise RuntimeError(f"no complete draft (stop_reason {resp.stop_reason})")
    return resp.parsed_output, {"request_id": resp._request_id, "usage": resp.usage.to_dict(), "input_message": msg}
