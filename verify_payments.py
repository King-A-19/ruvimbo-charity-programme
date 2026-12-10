
import sqlite3

connection = sqlite3.connect("instance/database.db")
cursor = connection.cursor()

# Count existing donation records
donation_count = cursor.execute(
    "SELECT COUNT(*) FROM donation"
).fetchone()[0]

# Check the payment reference index
payment_index = cursor.execute(
    """
    SELECT name
    FROM sqlite_master
    WHERE type = 'index'
    AND name = 'idx_donation_payment_reference'
    """
).fetchone()

print("Existing donations:", donation_count)
print("Payment reference index:", payment_index)

connection.close()
