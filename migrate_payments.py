
import sqlite3
from pathlib import Path

# Locate the existing database.
database_path = Path(__file__).parent / "instance" / "database.db"

# New columns to add.
new_columns = {
    "donor_name": "VARCHAR(150)",
    "donor_email": "VARCHAR(255)",
    "amount_cents": "INTEGER",
    "currency": "VARCHAR(3)",
    "payment_reference": "VARCHAR(100)",
    "payment_status": "VARCHAR(20)"
}

connection = sqlite3.connect(database_path)

try:
    cursor = connection.cursor()

    existing_columns = {
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(donation)"
        ).fetchall()
    }

    for column_name, column_type in new_columns.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE donation ADD COLUMN "
                f"{column_name} {column_type}"
            )
            print(f"Added column: {column_name}")
        else:
            print(f"Already exists: {column_name}")

    # Allow multiple historical NULL references,
    # but prevent duplicate actual payment references.
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_donation_payment_reference
        ON donation(payment_reference)
    """)

    connection.commit()
    print("\nDatabase migration completed successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
