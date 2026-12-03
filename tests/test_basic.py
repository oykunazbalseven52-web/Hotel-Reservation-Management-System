from datetime import date

from core.database import get_connection
from modules import payments, reservations


COUNT_RESERVATIONS = "SELECT COUNT(*) FROM reservations"
COUNT_PAYMENTS = "SELECT COUNT(*) FROM payments"


def count_rows(conn, sql):
    cursor = conn.cursor()
    cursor.execute(sql)
    total = cursor.fetchone()[0]
    cursor.close()
    return total


conn = get_connection()
assert conn is not None, "Could not connect. Check the DB_* environment variables."
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Run schema.sql and seed.sql before the tests."

reservations.create_reservation(conn, 1, 2, date(2027, 3, 5), date(2027, 3, 5))
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Invalid dates must be rejected"

reservations.create_reservation(conn, 2, 1, date(2027, 1, 11), date(2027, 1, 12))
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Overlapping reservation must be rejected"

reservations.create_reservation(conn, 2, 1, date(2027, 1, 15), date(2027, 1, 16))
assert count_rows(conn, COUNT_RESERVATIONS) == 7, "Same-day check-in after check-out must be allowed"

reservations.create_reservation(conn, 4, 3, date(2027, 1, 14), date(2027, 1, 16))
assert count_rows(conn, COUNT_RESERVATIONS) == 8, "Cancelled reservation must not block the room"

reservations.create_reservation(conn, 1, 5, date(2027, 3, 1), date(2027, 3, 2))
assert count_rows(conn, COUNT_RESERVATIONS) == 8, "Room in Maintenance must be rejected"

assert payments.get_remaining_balance(conn, 1) == 0, "Fully paid reservation must have balance 0"
assert payments.get_remaining_balance(conn, 3) == 2200, "Partly paid reservation balance is wrong"
assert payments.get_remaining_balance(conn, 9999) is None, "Unknown reservation must return None"

payments.record_payment(conn, 3, 2200.01, "Card")
assert count_rows(conn, COUNT_PAYMENTS) == 4, "Payment above remaining balance must be rejected"

payments.record_payment(conn, 5, 10, "Cash")
assert count_rows(conn, COUNT_PAYMENTS) == 4, "Payment for a cancelled reservation must be rejected"

payments.record_payment(conn, 3, 2200, "Card")
assert payments.get_remaining_balance(conn, 3) == 0, "Valid payment must reduce the balance"

conn.close()
print("All checks passed.")
