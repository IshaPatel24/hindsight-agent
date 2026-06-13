"""
seed_customers.py — Populate Hindsight with realistic demo data.

Run this BEFORE your demo to have memory already in place,
so judges see the agent immediately recalling history.

Usage:
    python data/seed_customers.py
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()

from backend.memory import retain_interaction
from backend.models import SentimentLevel

# Realistic customer scenarios
SEED_DATA = [
    # Alice — loyal customer, had a login issue that was resolved
    {
        "customer_id": "cust_alice_001",
        "customer_name": "Alice Chen",
        "interactions": [
            {
                "issue": "Cannot log in — password reset email not arriving",
                "resolution": "Checked spam folder, found email there. Advised to whitelist support@ourapp.com",
                "worked": True,
                "sentiment": SentimentLevel.neutral,
                "tags": ["login", "email", "password-reset"],
            },
            {
                "issue": "App crashing on iOS 17.4 when opening dashboard",
                "resolution": "Advised to update app to v2.3.1 from App Store — fixes iOS 17.4 crash",
                "worked": True,
                "sentiment": SentimentLevel.happy,
                "tags": ["mobile", "crash", "ios"],
            },
        ],
    },
    # Bob — frustrated customer, billing issue, failed resolution
    {
        "customer_id": "cust_bob_002",
        "customer_name": "Bob Martinez",
        "interactions": [
            {
                "issue": "Charged twice for Pro subscription in March",
                "resolution": "Escalated to billing team — refund of $49 issued within 5 business days",
                "worked": True,
                "sentiment": SentimentLevel.frustrated,
                "tags": ["billing", "duplicate-charge", "refund"],
            },
            {
                "issue": "Still seeing duplicate charge on April statement",
                "resolution": "Advised to check bank statement cycle — charge was from previous month",
                "worked": False,
                "sentiment": SentimentLevel.very_frustrated,
                "tags": ["billing", "duplicate-charge"],
            },
            {
                "issue": "Account showing wrong plan tier after upgrade",
                "resolution": "Manual plan refresh from admin panel — tier now correct",
                "worked": True,
                "sentiment": SentimentLevel.neutral,
                "tags": ["billing", "plan", "upgrade"],
            },
        ],
    },
    # Carol — power user, technical questions
    {
        "customer_id": "cust_carol_003",
        "customer_name": "Carol Zhang",
        "interactions": [
            {
                "issue": "API rate limit hit even on Enterprise plan — 429 errors",
                "resolution": "Explained burst vs sustained rate limits. Advised adding exponential backoff. Shared code sample.",
                "worked": True,
                "sentiment": SentimentLevel.neutral,
                "tags": ["api", "rate-limit", "enterprise"],
            },
            {
                "issue": "Webhook payloads not arriving for event type order.completed",
                "resolution": "Found misconfigured event filter in dashboard. Cleared filter, webhooks now firing correctly.",
                "worked": True,
                "sentiment": SentimentLevel.happy,
                "tags": ["webhook", "api", "integration"],
            },
        ],
    },
    # David — new customer with onboarding friction
    {
        "customer_id": "cust_david_004",
        "customer_name": "David Okonkwo",
        "interactions": [
            {
                "issue": "Cannot connect Slack integration — OAuth redirect failing",
                "resolution": "Redirect URI mismatch in OAuth app settings. Corrected to https://ourapp.com/auth/callback",
                "worked": True,
                "sentiment": SentimentLevel.frustrated,
                "tags": ["integration", "slack", "oauth"],
            },
        ],
    },
]


async def seed():
    print("🌱 Seeding Hindsight with demo customer data...\n")
    total = 0
    for customer in SEED_DATA:
        print(f"📋 Seeding: {customer['customer_name']} ({customer['customer_id']})")
        for interaction in customer["interactions"]:
            success = await retain_interaction(
                customer_id=customer["customer_id"],
                customer_name=customer["customer_name"],
                issue=interaction["issue"],
                resolution=interaction["resolution"],
                worked=interaction["worked"],
                sentiment=interaction["sentiment"],
                tags=interaction["tags"],
            )
            status = "✅" if success else "❌"
            print(f"  {status} {interaction['issue'][:60]}...")
            total += 1

    print(f"\n✅ Seeded {total} interactions for {len(SEED_DATA)} customers.")
    print("\n🎯 Demo customer IDs:")
    for c in SEED_DATA:
        print(f"  {c['customer_id']} — {c['customer_name']}")
    print("\nNow run: uvicorn backend.main:app --reload")


if __name__ == "__main__":
    asyncio.run(seed())
