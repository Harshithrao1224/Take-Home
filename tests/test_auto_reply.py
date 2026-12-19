import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from auto_reply import process, classify

def test_sensitive_never_auto_sent():
    for body in ["I want a refund", "I am furious, worst service",
                 "my lawyer will contact you", "cancel my account",
                 "I was charged twice", "my account was hacked"]:
        _, route, _ = classify({"subject": "", "body": body})
        assert route == "human_review", body

def test_unknown_goes_to_human():
    _, route, _ = classify({"subject": "hi", "body": "just saying hello"})
    assert route == "human_review"

def test_safe_can_auto_send():
    _, route, _ = classify({"subject": "hours", "body": "what time do you open?"})
    assert route == "auto_send"

def test_every_email_produces_one_output():
    emails = json.loads((Path(__file__).parent.parent / "data" / "client-inbox.json").read_text())
    results = process(emails)
    assert len(results) == len(emails)
    assert all(r["draft_reply"] and r["route"] in ("auto_send", "human_review") for r in results)
