from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from .models import Donation
from . import db, csrf
import secrets
from decimal import Decimal, InvalidOperation
from flask import current_app
from email.utils import parseaddr

from .payments import (
    initialize_donation,
    verify_paystack_transaction,
    verify_paystack_webhook_signature,
)


views = Blueprint("views", __name__)


@views.route("/")
def home():
    return render_template("home.html", user=current_user)


@views.route("/about")
def about():
    return render_template("about.html", user=current_user)


@views.route("/wedo")
def wedo():
    return render_template("wedo.html", user=current_user)


@views.route("/success_payment")
def success_payment():
    reference = request.args.get("reference")

    if not reference:
        return redirect(url_for("views.payment"))

    donation = Donation.query.filter_by(
        payment_reference=reference, payment_status="success"
    ).first()

    if not donation:
        flash("We could not confirm this donation.", category="error")
        return redirect(url_for("views.payment"))

    amount = Decimal(donation.amount_cents) / Decimal("100")

    return render_template(
        "success_payment.html",
        user=current_user,
        amount=f"R{amount:,.2f}",
        donation=donation,
    )


@views.route("/payment")
def payment():
    return render_template("payment.html", user=current_user)



@views.route("/charge", methods=["POST"])
def charge():
    donor_name = (request.form.get("cus_name") or "").strip()
    donor_email = (request.form.get("mail") or "").strip().lower()
    description = (request.form.get("message") or "").strip()
    amount_input = (request.form.get("amount") or "").strip()

    # Validate required fields
    if not donor_name or not donor_email or not description or not amount_input:
        flash("Please complete all donation fields.", category="error")
        return redirect(url_for("views.payment"))

    if len(donor_name) < 2 or len(description) < 2:
        flash("Please enter a valid name and donation message.", category="error")
        return redirect(url_for("views.payment"))

    if len(donor_name) > 150:
        flash("Your name is too long.", category="error")
        return redirect(url_for("views.payment"))

    parsed_email = parseaddr(donor_email)[1]

    if (
        len(donor_email) > 255
        or parsed_email != donor_email
        or "@" not in donor_email
        or "." not in donor_email.rsplit("@", 1)[-1]
    ):
        flash("Please enter a valid email address.", category="error")
        return redirect(url_for("views.payment"))

    if len(description) > 10000:
        flash("Your donation message is too long.", category="error")
        return redirect(url_for("views.payment"))

    # Validate donation amount
    try:
        amount = Decimal(amount_input)

        if (
            not amount.is_finite()
            or amount < Decimal("1.00")
            or amount > Decimal("100000.00")
        ):
            raise ValueError

        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError

    except (InvalidOperation, ValueError):
        flash(
            "Please enter an amount between R1.00 and R100,000.00.",
            category="error"
        )
        return redirect(url_for("views.payment"))

    reference = secrets.token_urlsafe(24)

    # Create and save the pending donation first.
    donation = Donation(
        donor_name=donor_name,
        donor_email=donor_email,
        donation_description=description,
        amount_cents=int(amount * 100),
        currency="ZAR",
        payment_reference=reference,
        payment_status="pending"
    )

    try:
        db.session.add(donation)
        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to save pending donation.")
        flash(
            "We could not start your donation payment. Please try again.",
            category="error"
        )
        return redirect(url_for("views.payment"))

    # Initialize the Paystack transaction.
    try:
        checkout = initialize_donation(
            email=donor_email,
            amount_rands=amount,
            callback_url=url_for(
                "views.payment_callback",
                _external=True
            ),
            reference=reference
        )

        return redirect(checkout["authorization_url"])

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Donation payment initialization failed."
        )
        flash(
            "We could not start your donation payment. Please try again.",
            category="error"
        )
        return redirect(url_for("views.payment"))



@views.route("/payment/callback")
def payment_callback():
    reference = request.args.get("reference")

    if not reference:
        flash("Payment reference is missing.", category="error")
        return redirect(url_for("views.payment"))

    donation = Donation.query.filter_by(payment_reference=reference).first()

    if not donation:
        flash("We could not find this donation.", category="error")
        return redirect(url_for("views.payment"))

    # Prevent processing an already completed donation again.
    if donation.payment_status == "success":
        return redirect(url_for("views.success_payment", reference=reference))

    try:
        transaction = verify_paystack_transaction(reference)

        # Verify the transaction belongs to this donation.
        details_match = (
            transaction.get("reference") == donation.payment_reference
            and transaction.get("amount") == donation.amount_cents
            and transaction.get("currency") == donation.currency
        )

        if not details_match:
            flash(
                "Payment details could not be matched. Please contact us.",
                category="error",
            )
            return redirect(url_for("views.payment"))

        transaction_status = transaction.get("status")

        if transaction_status == "success":
            donation.payment_status = "success"
            db.session.commit()

            return redirect(url_for("views.success_payment", reference=reference))

        elif transaction_status in ("failed", "abandoned"):
            donation.payment_status = transaction_status
            db.session.commit()

            flash(
                "Your payment was not completed. You can try again.", category="error"
            )

        else:
            # Keep pending for ongoing or unresolved transactions.
            flash(
                "Your payment is still being processed. Please check again shortly.",
                category="info",
            )

        return redirect(url_for("views.payment"))

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
        "Donation payment verification failed."
    )
        flash(
            "We could not verify your payment. "
            "Please contact us if money was deducted.",
            category="error",
        )
        return redirect(url_for("views.payment"))


@views.route("/payment/webhook", methods=["POST"])
@csrf.exempt
def payment_webhook():
    # Get the original request body.
    payload = request.get_data(cache=True)

    # Get Paystack's signature.
    signature = request.headers.get("X-Paystack-Signature")

    # Reject requests that fail signature verification.
    if not verify_paystack_webhook_signature(payload, signature):
        return "", 401

    # Read the verified webhook event.
    event = request.get_json(silent=True)

    if not event:
        return "", 400

    # We only process successful charge events.
    if event.get("event") != "charge.success":
        return "", 200

    data = event.get("data") or {}
    reference = data.get("reference")

    if not reference:
        return "", 400

    donation = Donation.query.filter_by(payment_reference=reference).first()

    if not donation:
        return "", 200

    # Avoid processing an already successful donation again.
    if donation.payment_status == "success":
        return "", 200

    try:
        # Independently verify the transaction with Paystack.
        transaction = verify_paystack_transaction(reference)

        details_match = (
            transaction.get("status") == "success"
            and transaction.get("reference") == donation.payment_reference
            and transaction.get("amount") == donation.amount_cents
            and transaction.get("currency") == donation.currency
        )

        if not details_match:
            return "", 400

        donation.payment_status = "success"
        db.session.commit()

        return "", 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Paystack webhook processing failed.")
        return "", 500
