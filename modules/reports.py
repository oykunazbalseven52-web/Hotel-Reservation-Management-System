import mysql.connector


def revenue_by_room_type(conn):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT t.type_name, COUNT(res.reservation_id), COALESCE(SUM(res.total_price), 0)
               FROM room_types t
               JOIN rooms r ON r.type_id = t.type_id
               LEFT JOIN reservations res ON res.room_id = r.room_id AND res.status = 'Confirmed'
               GROUP BY t.type_name
               ORDER BY t.type_name"""
        )
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        if cursor is not None:
            cursor.close()


def payments_by_method(conn):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT payment_method, COUNT(*), SUM(amount)
               FROM payments
               GROUP BY payment_method"""
        )
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        if cursor is not None:
            cursor.close()
