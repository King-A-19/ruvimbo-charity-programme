
from . import db
from flask_login import UserMixin



class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Existing fields - preserved for historical records
    donation_description = db.Column(db.String(10000))
    donation_amount = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    # New payment fields
    donor_name = db.Column(db.String(150))
    donor_email = db.Column(db.String(255))

    amount_cents = db.Column(db.Integer)
    currency = db.Column(db.String(3), default="ZAR")
    payment_status = db.Column(
        db.String(20),
        default="pending",
        nullable=False
    )

    payment_reference = db.Column(db.String(100), unique=True)
    payment_status = db.Column(db.String(20), default="pending")

    donations_user = db.relationship("User", back_populates="donations")



class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(150))
    donations = db.relationship("Donation", back_populates="donations_user")