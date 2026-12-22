import mysql.connector

BALANCE_SQL = """SELECT status, total_price - (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE reservation_id = %s)
                 FROM reservations WHERE reservation_id = %s"""


def record_payment(conn, reservation_id, amount, payment_method):
    cursor = conn.cursor()
    try:
        cursor.execute(BALANCE_SQL, (reservation_id, reservation_id))
        row = cursor.fetchone()
        if row is None:
            return "Reservation not found."
        status, remaining = row
        if status == "Cancelled":
            return "Cannot record a payment for a cancelled reservation."
        if amount > remaining:
            return f"Amount is more than the remaining balance ({remaining})."
        sql = "INSERT INTO payments (reservation_id, amount, payment_date, payment_method) VALUES (%s, %s, CURDATE(), %s)"
        cursor.execute(sql, (reservation_id, amount, payment_method))
        conn.commit()
        return "Payment recorded."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()


def list_payments(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT payment_id, reservation_id, amount, payment_date, payment_method FROM payments ORDER BY payment_id")
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()


def delete_payment(conn, payment_id):
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM payments WHERE payment_id = %s", (payment_id,))
        if cursor.rowcount == 0:
            return "Payment not found."
        conn.commit()
        return "Payment deleted."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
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
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()
