from datetime import date

from core.database import get_connection
from modules import guests, payments, reservations, rooms


COUNT_RESERVATIONS = "SELECT COUNT(*) FROM reservations"
COUNT_PAYMENTS = "SELECT COUNT(*) FROM payments"
COUNT_ROOMS = "SELECT COUNT(*) FROM rooms"
COUNT_GUESTS = "SELECT COUNT(*) FROM guests"


def count_rows(conn, sql):
    cursor = conn.cursor()
    cursor.execute(sql)
    total = cursor.fetchone()[0]
    cursor.close()
    return total


conn = get_connection()
assert conn is not None, "Could not connect. Check the DB_* environment variables."
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Run schema.sql and seed.sql before the tests."

message = reservations.create_reservation(conn, 1, 2, date(2027, 3, 5), date(2027, 3, 5))
assert message == "Check-out date must be after check-in date.", message
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Invalid dates must be rejected"

message = reservations.create_reservation(conn, 2, 1, date(2027, 1, 11), date(2027, 1, 12))
assert message == "Room already has a confirmed reservation for these dates.", message
assert count_rows(conn, COUNT_RESERVATIONS) == 6, "Overlapping reservation must be rejected"

message = reservations.create_reservation(conn, 2, 1, date(2027, 1, 15), date(2027, 1, 16))
assert message == "Reservation created. Total price: 500.00", message
assert count_rows(conn, COUNT_RESERVATIONS) == 7, "Same-day check-in after check-out must be allowed"

message = reservations.create_reservation(conn, 4, 3, date(2027, 1, 14), date(2027, 1, 16))
assert message == "Reservation created. Total price: 1600.00", message
assert count_rows(conn, COUNT_RESERVATIONS) == 8, "Cancelled reservation must not block the room"

message = reservations.create_reservation(conn, 1, 5, date(2027, 3, 1), date(2027, 3, 2))
assert message == "Room is under maintenance.", message
assert count_rows(conn, COUNT_RESERVATIONS) == 8, "Room in Maintenance must be rejected"

assert payments.get_remaining_balance(conn, 1) == 0, "Fully paid reservation must have balance 0"
assert payments.get_remaining_balance(conn, 3) == 2200, "Partly paid reservation balance is wrong"
assert payments.get_remaining_balance(conn, 9999) is None, "Unknown reservation must return None"

message = payments.record_payment(conn, 3, 2200.01, "Card")
assert message == "Amount is more than the remaining balance (2200.00).", message
assert count_rows(conn, COUNT_PAYMENTS) == 4, "Payment above remaining balance must be rejected"

message = payments.record_payment(conn, 5, 10, "Cash")
assert message == "Cannot record a payment for a cancelled reservation.", message
assert count_rows(conn, COUNT_PAYMENTS) == 4, "Payment for a cancelled reservation must be rejected"

message = payments.record_payment(conn, 3, 2200, "Card")
assert message == "Payment recorded.", message
assert payments.get_remaining_balance(conn, 3) == 0, "Valid payment must reduce the balance"

message = rooms.delete_room(conn, 1)
assert message == "Cannot delete: this room has reservations.", message
assert count_rows(conn, COUNT_ROOMS) == 8, "Room with reservations must not be deleted"

message = guests.delete_guest(conn, 1)
assert message == "Cannot delete: this guest has reservations.", message
assert count_rows(conn, COUNT_GUESTS) == 5, "Guest with reservations must not be deleted"

conn.close()
print("All checks passed.")
