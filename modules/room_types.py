import mysql.connector


def add_room_type(conn, type_name, capacity, price_per_night):
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO room_types (type_name, capacity, price_per_night) VALUES (%s, %s, %s)"
        cursor.execute(sql, (type_name, capacity, price_per_night))
        conn.commit()
        return "Room type added."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()


def list_room_types(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT type_id, type_name, capacity, price_per_night FROM room_types ORDER BY type_id")
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()


def update_room_price(conn, type_id, new_price):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT type_id FROM room_types WHERE type_id = %s", (type_id,))
        if cursor.fetchone() is None:
            return "Room type not found."
        cursor.execute("UPDATE room_types SET price_per_night = %s WHERE type_id = %s", (new_price, type_id))
        conn.commit()
        return "Room price updated."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()
