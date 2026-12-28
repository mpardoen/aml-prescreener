"""Every number in docs/dataset-spec.md, in one place.

Changing a value here and the version number gives a new dataset version (spec section 1).
"""
import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

VERSION = "v1.3"
# What changed against earlier versions (shown in the README). The generated data is identical
# across these versions; only the evaluation files differ.
CHANGES = [
    ("v1.3", "2026-10-24", "Gold citations: S09 requires only p. 12 of FI's Länsförsäkringar Bank decision (the finding "
     "on alert handling, prioritisation and time frames); p. 11 (mostly model validation) and p. 13 (the conclusion "
     "under 2 kap. 8 §) are acceptable. S11 also accepts SFS 2017:630 3 kap. 19 § (the PEP measures at stake)."),
    ("v1.2", "2026-10-20", "Gold citations: where the data shows the customer record to be out of date (30-day "
     "inflow at least twice the declared expected turnover, or a required field empty: S01, S03, S04, S06, S08, "
     "S09), SFS 2017:630 3 kap. 13 § (keeping customer knowledge current) is also acceptable."),
    ("v1.1", "2026-10-20", "Gold citations (`showcase.csv`): the acceptable tier of every queued showcase now also "
     "holds the duties that apply to handling any alert (monitoring, assessment, keeping the record) and, for the "
     "crime showcases, reporting and refraining from the transaction. S11 also accepts SFS 2017:630 3 kap. 13 §. "
     "Transactions, customers, alerts and facts are unchanged."),
]
SEED = 20261019
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "data", "synthetic", VERSION)
CALIBRATION_FILE = os.path.join(HERE, "calibration.json")
GOLD_CITATIONS_FILE = os.path.join(HERE, "gold_citations.json")
# Raw SynthAML files live outside the repo (spec section 5).
SYNTHAML_DIR = os.environ.get("SYNTHAML_DIR", os.path.join(os.path.expanduser("~"), ".cache", "aml-prescreener", "synthaml"))

BANK_NAME = "Fiktivbanken AB"
LICENCE = "CC BY 4.0"
CREDIT_LINE = "Fiktivbanken synthetic AML dataset, by Maxime Pardoen, AML Prescreener project, CC BY 4.0"

# --- Time and calendar (section 2) ---
TZ = ZoneInfo("Europe/Stockholm")


def local(y, m, d, hh=0, mm=0, ss=0):
    return datetime(y, m, d, hh, mm, ss, tzinfo=TZ)


# Windows: [start, end). Transactions stop at the queue moment, so nothing after it exists.
WINDOWS = [
    (local(2025, 4, 1), local(2026, 4, 10, 6)),
    (local(2027, 4, 1), local(2028, 4, 10, 6)),
]
QUEUE_TIMES = [local(2026, 4, 10, 6), local(2028, 4, 10, 6)]
BATCH_HOUR = 6  # rules run at 06:00 on every banking day, covering everything since the previous batch
AMLR_SWITCH = date(2027, 7, 10)
HISTORY_DAYS = 365
PAYDAY = 25

# --- Population (sections 2 and 4) ---
N_CUSTOMERS = 500
SEGMENTS = {  # segment: share
    "salaried": 0.40,
    "student": 0.12,
    "pensioner": 0.15,
    "low_activity": 0.13,
    "sole_trader": 0.08,
    "small_company": 0.12,
}
BUSINESS_SEGMENTS = {"small_company"}  # sole traders are natural persons with a business account
NEW_CUSTOMER_SHARE = 0.06  # onboarded inside a window
DECLARED_PEP_SHARE = 0.02
PEP_LIST_SIZE = 300
PEP_LIST_MIX = {"PEP": 150, "family member": 100, "close associate": 50}
N_NAMESAKES = 6  # background customers sharing a name (not birth year) with a list entry
EUR_SEK = 11.00

# --- Limits (section 4) ---
ATM_DAILY_LIMIT = 10_000
SWISH_DAILY_LIMIT = 150_000

# --- Screening (sections 4 and 6) ---
SCREEN_THRESHOLD = 0.85
SCREEN_RECORD_FLOOR = 0.75  # hits below this are not written to screening_hits.csv
BIRTH_YEAR_MISMATCH_FACTOR = 0.87  # exact name, wrong birth year: still above the threshold

# --- Monitoring rules (section 6). Fiktivbanken's own internal choices. ---
RULES = {
    "R1": {"description": "Cash near internal limit: at least 3 cash deposits (branch or deposit machine) of SEK 8,000-9,999.99 within 7 days. SEK 10,000 is the bank's own limit above which staff must ask about origin.",
           "params": {"min_count": 3, "amount_min": 8000, "amount_max": 9999.99, "window_days": 7, "cooldown_days": 7}},
    "R2": {"description": "Swish fan-in: at least 10 incoming Swish payments from at least 8 senders within 3 days. Suppressed for 6 months after an R2 alert on the same customer.",
           "params": {"min_count": 10, "min_senders": 8, "window_days": 3, "suppression_days": 182}},
    "R3": {"description": "Pass-through: at least 80% of the 7-day inflow leaves within 24 hours of arriving, inflow at least SEK 50,000.",
           "params": {"window_days": 7, "forward_hours": 24, "min_share": 0.80, "min_inflow": 50000, "cooldown_days": 7}},
    "R4": {"description": "Dormant reactivation: 180 days with no customer-initiated activity, observed inside the data window, then turnover of at least SEK 100,000 within 30 days.",
           "params": {"dormant_days": 180, "turnover_days": 30, "min_turnover": 100000}},
    "R5": {"description": "New foreign counterparty: outgoing international transfer of at least SEK 30,000 to a counterparty first seen within 30 days.",
           "params": {"min_amount": 30000, "new_days": 30}},
    "R6": {"description": "PEP mismatch: declared PEP status differs from the screening result (hit with score at least 0.85, or no hit). Blank declaration counts as 'no'.",
           "params": {"threshold": SCREEN_THRESHOLD}},
}

# --- Queue composition (section 7) ---
QUEUE_TARGETS = {
    1: {"crime": 6, "review needed": 2, "legitimate": 27, "total": 35},
    2: {"crime": 3, "review needed": 1, "legitimate": 11, "total": 15},
}
PEP_ALERTS_TOTAL = 4
HISTORY_REPORTED_SHARE = 0.04  # simulated past outcome for background alerts

# --- Noise (section 4) ---
T3_TEXTS = ["koncernlån", "aktieägartillskott"]
T3_TEXT_COMPANY_SHARE = 0.15

# Days on which no background KYC review or onboarding is placed, so background screenings never
# land in a queue batch (the four PEP alerts in the queues are all placed cases).
QUIET_SCREENING_DAYS = {date(2026, 4, 9), date(2026, 4, 10), date(2028, 4, 7), date(2028, 4, 8),
                        date(2028, 4, 9), date(2028, 4, 10)}

ONE_DAY = timedelta(days=1)
