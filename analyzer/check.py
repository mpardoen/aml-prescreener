"""Preflight before a paid run; nothing here is billed.

    .venv/Scripts/python analyzer/check.py [S01]

Checks the dataset, Ollama and the legal index, then, if credentials are set, that the model is
reachable (models.retrieve) and how many input tokens the draft request for one showcase takes
(messages.count_tokens, free).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
from loader import Fiktivbanken  # noqa: E402

import draft as D  # noqa: E402
import evidence as E  # noqa: E402
import legal  # noqa: E402
import run  # noqa: E402


def ok(name, detail=""):
    print(f"ok    {name}{': ' + detail if detail else ''}")


def fail(name, detail):
    print(f"FAIL  {name}: {detail}")
    sys.exit(1)


def main():
    show = sys.argv[1] if len(sys.argv) > 1 else "S01"
    sc = run.showcase_alerts()
    if show not in sc:
        fail("showcase", f"{show} has no queue alert")
    alert_id = sc[show]
    q = run.queue_of(alert_id)
    ctx, ev = E.build(Fiktivbanken(K.DATASET, q), alert_id)
    date = ctx["alert"]["raised_at"][:10]
    ok("dataset", f"{show} = {alert_id}, queue {q}, raised {date}")
    try:
        legal.embed(["test"])
    except Exception as e:
        fail("ollama", f"{K.OLLAMA_EMBED} ({K.EMBED_MODEL}): {e}")
    ok("ollama", K.EMBED_MODEL)
    try:
        search = legal.LegalSearch()
    except Exception as e:
        fail("legal index", f"{K.LEGAL_INDEX}: {e}")
    cands = legal.candidates(search, ctx["alert"], ctx["customer"], date, ctx["as_of"])
    ok("legal index", f"{len(cands)} sources for {show}")

    import anthropic
    try:
        client = K.client()
        info = client.models.retrieve(K.MODEL)
    except anthropic.APIStatusError as e:
        fail("api", f"{type(e).__name__} {e.status_code}: {e.message}")
    except Exception as e:
        fail("api", f"no usable credentials ({type(e).__name__}: {e})")
    ok("api", f"{info.id} reachable")
    msg = ev + "\n\n" + D.sources_block(cands, date) + "\n\nDraft the case narrative for this alert."
    n = client.messages.count_tokens(model=K.MODEL, system=D.SYSTEM, messages=[{"role": "user", "content": msg}],
                                     output_format=D.Draft).input_tokens
    ok("tokens", f"draft request for {show}: {n} input tokens")


if __name__ == "__main__":
    main()
