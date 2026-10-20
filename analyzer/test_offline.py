"""Offline test of the model-calling code: draft.py and claims.py against a mocked Messages API,
so the request shape, the structured-output parsing and the stop_reason handling are exercised
without credentials or cost.

    .venv/Scripts/python analyzer/test_offline.py
"""
import json
import os
import sys

import httpx2 as httpx

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anthropic  # noqa: E402

import claims as CL  # noqa: E402
import config as K  # noqa: E402
import draft as D  # noqa: E402

DRAFT = {"recommendation": "escalate", "points_for_explanation": [], "points_against_explanation": [{"point": "fast forwarding", "example": "SEK 67 700.00 within 24 hours"}], "checks_before_closing": [], "risk_score": 80, "narrative": "Trigger\nR2 fired.", "kyc_action": False,
         "citations": [{"source_id": "L1", "supports": "examination"}], "kyc_action_detail": "", "profile_update": False, "profile_update_detail": "", "open_questions": []}
CLAIMS = {"claims": [{"quote": "R2 fired", "fact": "rule_ids", "value": "R2", "approx": False}]}


def client_returning(payload, stop_reason="end_turn", seen=None):
    def handler(request):
        if seen is not None:
            seen.append(json.loads(request.content))
        return httpx.Response(200, headers={"request-id": "req_test"}, json={
            "id": "msg_test", "type": "message", "role": "assistant", "model": K.MODEL,
            "content": [{"type": "text", "text": json.dumps(payload)}], "stop_reason": stop_reason,
            "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 5}})
    return anthropic.Anthropic(api_key="test", max_retries=0, http_client=httpx.Client(transport=httpx.MockTransport(handler)))


def main():
    cands = [{"id": "L1", "doc": "SFS 2017:630", "ref": "3 kap. 1 §", "version": "v1", "valid_from": "2017-08-01",
              "valid_to": None, "kind": "statute", "lang": "sv", "text": "Övervakning ..."}]
    seen = []
    d, meta = D.draft(client_returning(DRAFT, seen=seen), "# Evidence\n...", cands, "2026-04-10")
    body = seen[0]
    assert body["model"] == K.MODEL and body["output_config"]["effort"] == K.EFFORT, body.keys()
    assert body["output_config"]["format"]["type"] == "json_schema", body["output_config"]
    assert "temperature" not in body and body["messages"][-1]["role"] == "user"
    assert d.recommendation == "escalate" and d.citations[0].source_id == "L1"
    assert meta["request_id"] == "req_test" and meta["usage"]["output_tokens"] == 5
    print("draft: request shape and parsing ok")

    for stop, err in (("refusal", D.RefusalError), ("max_tokens", RuntimeError)):
        try:
            D.draft(client_returning(DRAFT, stop_reason=stop), "x", cands, "2026-04-10")
            raise AssertionError(f"{stop} not raised")
        except err:
            pass
    print("draft: refusal and max_tokens raise")

    seen = []
    cl, meta = CL.extract(client_returning(CLAIMS, seen=seen), "R2 fired.", {"rule_ids": "set"})
    assert seen[0]["model"] == CL.EXTRACTOR_MODEL and "rule_ids (set)" in seen[0]["messages"][0]["content"]
    assert cl == CLAIMS["claims"]
    print("claims: request shape and parsing ok")
    print("schema sent for Draft:", json.dumps(body["output_config"]["format"]["schema"])[:300], "...")


if __name__ == "__main__":
    main()
