#!/usr/bin/env python3
"""Classify client emails, draft replies, escalate risky ones to human review.

Rule-based v1 (no API key needed, deterministic, explainable):
safe/low-risk categories -> auto_send draft
sensitive categories (refund, complaint, legal, angry, account/security,
payment dispute, cancellation) -> human_review, NEVER auto-send.
Every input email produces exactly one output record.
"""
import json, re, sys
from pathlib import Path

RISKY = {
    "refund": ["refund", "money back", "chargeback"],
    "complaint": ["complaint", "unacceptable", "disappointed", "terrible", "worst", "angry", "furious"],
    "legal": ["legal", "lawyer", "court", "lawsuit", "regulator", "gdpr", "data deletion"],
    "payment_dispute": ["charged twice", "wrong charge", "billing error", "dispute"],
    "account_security": ["hacked", "unauthorized", "password reset failed", "locked out", "security breach"],
    "cancellation": ["cancel my", "cancellation", "terminate contract", "close my account"],
}
SAFE = {
    "hours_location": ["opening hours", "what time", "where are you", "address", "location"],
    "pricing_info": ["price", "pricing", "how much", "cost of"],
    "booking": ["book", "booking", "appointment", "schedule a", "reschedule"],
    "status_update": ["status", "tracking", "where is my order", "delivery update"],
    "general_info": ["how do i", "how to", "do you offer", "information about"],
}
TEMPLATES = {
    "hours_location": "Thanks for reaching out! Our team will confirm our current hours and location shortly. If this is urgent, please reply to this email.",
    "pricing_info": "Thanks for your interest! Pricing depends on your exact needs, so a member of our team will share the right options for you shortly.",
    "booking": "Thanks! We've received your booking request and will confirm the details with you shortly.",
    "status_update": "Thanks for checking in! We're looking into the status for you and will update you shortly.",
    "general_info": "Thanks for your message! We've received it and a member of our team will get back to you shortly.",
    "unknown": "Thanks for your message! We've received it and will get back to you shortly.",
}

def classify(email: dict) -> tuple[str, str, list[str]]:
    text = f"{email.get('subject','')} {email.get('body','')}".lower()
    for category, keywords in RISKY.items():
        hits = [k for k in keywords if k in text]
        if hits:
            return category, "human_review", hits
    for category, keywords in SAFE.items():
        hits = [k for k in keywords if k in text]
        if hits:
            return category, "auto_send", hits
    return "unknown", "human_review", []  # unknown is never auto-sent

def draft_reply(email: dict, category: str, route: str) -> str:
    name = (email.get("from_name") or "there").split()[0]
    if route == "human_review":
        return (f"Hi {name}, thanks for writing to us. "
                "We've flagged your message for a member of our team to review personally, "
                "and they'll follow up with you directly. We appreciate your patience.")
    return f"Hi {name}, {TEMPLATES.get(category, TEMPLATES['unknown'])}"

def process(emails: list[dict]) -> list[dict]:
    out = []
    for i, email in enumerate(emails):
        category, route, hits = classify(email)
        out.append({
            "id": email.get("id", i),
            "from": email.get("from", ""),
            "subject": email.get("subject", ""),
            "category": category,
            "route": route,               # auto_send | human_review
            "matched_signals": hits,
            "draft_reply": draft_reply(email, category, route),
        })
    return out

def main(argv):
    src = Path(argv[1]) if len(argv) > 1 else Path(__file__).parent / "data" / "client-inbox.json"
    dst = Path(argv[2]) if len(argv) > 2 else Path(__file__).parent / "output.json"
    emails = json.loads(src.read_text())
    if isinstance(emails, dict):
        emails = emails.get("emails", [])
    results = process(emails)
    dst.write_text(json.dumps(results, indent=2))
    auto = sum(r["route"] == "auto_send" for r in results)
    print(f"{len(results)} emails -> {auto} auto_send, {len(results)-auto} human_review -> {dst}")

if __name__ == "__main__":
    main(sys.argv)
