import mysql.connector

ROOM_COLUMNS = """SELECT r.room_id, r.room_number, t.type_name, r.floor, r.status, t.price_per_night
                  FROM rooms r JOIN room_types t ON r.type_id = t.type_id"""


def add_room(conn, room_number, type_id, floor):
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO rooms (room_number, type_id, floor) VALUES (%s, %s, %s)"
        cursor.execute(sql, (room_number, type_id, floor))
        conn.commit()
        return "Room added."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()


def list_rooms(conn):
    cursor = conn.cursor()
    try:
        cursor.execute(ROOM_COLUMNS + " ORDER BY r.room_number")
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()


def update_room_status(conn, room_id, status):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT room_id FROM rooms WHERE room_id = %s", (room_id,))
        if cursor.fetchone() is None:
            return "Room not found."
        cursor.execute("UPDATE rooms SET status = %s WHERE room_id = %s", (status, room_id))
        conn.commit()
        return "Room status updated."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()


def delete_room(conn, room_id):
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM rooms WHERE room_id = %s", (room_id,))
        if cursor.rowcount == 0:
            return "Room not found."
        conn.commit()
        return "Room deleted."
    except mysql.connector.IntegrityError:
        conn.rollback()
        return "Cannot delete: this room has reservations."
    except mysql.connector.Error as err:
        conn.rollback()
        return f"Database error: {err}"
    finally:
        cursor.close()


def search_available_rooms(conn, check_in, check_out):
    cursor = conn.cursor()
    try:
        sql = ROOM_COLUMNS + """ WHERE r.status = 'Active' AND NOT EXISTS (
                     SELECT 1 FROM reservations res WHERE res.room_id = r.room_id
                     AND res.status = 'Confirmed' AND res.check_in < %s AND res.check_out > %s)
                 ORDER BY r.room_number"""
        cursor.execute(sql, (check_out, check_in))
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()
