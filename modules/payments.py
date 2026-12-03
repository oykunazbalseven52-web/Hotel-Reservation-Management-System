import mysql.connector

BALANCE_SQL = """SELECT status, total_price - (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE reservation_id = %s)
                 FROM reservations WHERE reservation_id = %s"""


def record_payment(conn, reservation_id, amount, payment_method):
    cursor = conn.cursor()
    try:
        cursor.execute(BALANCE_SQL, (reservation_id, reservation_id))
        row = cursor.fetchone()
        if row is None:
            print("Reservation not found.")
            return
        status, remaining = row
        if status == "Cancelled":
            print("Cannot record a payment for a cancelled reservation.")
            return
        if amount > remaining:
            print(f"Amount is more than the remaining balance ({remaining}).")
            return
        sql = "INSERT INTO payments (reservation_id, amount, payment_date, payment_method) VALUES (%s, %s, CURDATE(), %s)"
        cursor.execute(sql, (reservation_id, amount, payment_method))
        conn.commit()
        print("Payment recorded.")
    except mysql.connector.Error as err:
        conn.rollback()
        print("Database error:", err)
    finally:
        cursor.close()


def list_payments(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT payment_id, reservation_id, amount, payment_date, payment_method FROM payments ORDER BY payment_id")
        print(f"{'ID':<5}{'Reservation':<13}{'Amount':>10}  {'Date':<12}{'Method':<8}")
        for payment_id, reservation_id, amount, payment_date, method in cursor.fetchall():
            print(f"{payment_id:<5}{reservation_id:<13}{amount:>10}  {str(payment_date):<12}{method:<8}")
    except mysql.connector.Error as err:
        print("Database error:", err)
    finally:
        cursor.close()


def get_remaining_balance(conn, reservation_id):
    cursor = conn.cursor()
    try:
        cursor.execute(BALANCE_SQL, (reservation_id, reservation_id))
        row = cursor.fetchone()
        if row is None:
            return None
        return row[1]
    except mysql.connector.Error as err:
        print("Database error:", err)
        return None
    finally:
        cursor.close()
