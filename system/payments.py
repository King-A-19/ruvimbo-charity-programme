
import os
from decimal import Decimal, InvalidOperation
import requests
import hashlib
import hmac
from urllib.parse import quote

PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")
PAYSTACK_BASE_URL = "https://api.paystack.co"


def validate_paystack_config():
    if not PAYSTACK_SECRET_KEY:
        raise RuntimeError("PAYSTACK_SECRET_KEY is missing.")

    if not PAYSTACK_SECRET_KEY.startswith(("sk_test_", "sk_live_")):
        raise RuntimeError("PAYSTACK_SECRET_KEY has an invalid format.")

def fetch_paystack_balance():
    validate_paystack_config()

    response = requests.get(
        f"{PAYSTACK_BASE_URL}/balance",
        headers={
            "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json"
        },
        timeout=15
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("status"):
        raise RuntimeError(
            result.get("message", "Paystack request failed.")
        )

    return result.get("data", [])


def initialize_donation(email, amount_rands, callback_url, reference):
    validate_paystack_config()

    # Convert rand to cents safely.
    try:
        amount = Decimal(str(amount_rands))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Please enter a valid donation amount.") from None

    if (
        not amount.is_finite()
        or amount < Decimal("1.00")
        or amount > Decimal("100000.00")
    ):
        raise ValueError(
            "Donations must be between R1.00 and R100,000.00."
    )

    # Donations must have no more than two decimal places.
    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Donation amounts can have at most two decimal places.")

    amount_cents = int(amount * 100)

    payload = {
        "email": email,
        "amount": amount_cents,
        "currency": "ZAR",
        "reference": reference,
        "callback_url": callback_url
    }

    response = requests.post(
        f"{PAYSTACK_BASE_URL}/transaction/initialize",
        headers={
            "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("status"):
        raise RuntimeError(
            result.get("message", "Could not initialize donation.")
        )

    return result["data"]

def verify_paystack_transaction(reference):
    validate_paystack_config()

    response = requests.get(
        f"{PAYSTACK_BASE_URL}/transaction/verify/{quote(reference, safe='')}",
        headers={
            "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json"
        },
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("status"):
        raise RuntimeError(
            result.get("message", "Payment verification failed.")
        )

    return result["data"]

def verify_paystack_webhook_signature(payload, signature):
    validate_paystack_config()

    if not signature:
        return False

    expected_signature = hmac.new(
        PAYSTACK_SECRET_KEY.encode("utf-8"),
        payload,
        hashlib.sha512
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)