import mysql.connector
from mysql.connector import errorcode

def add_guest(conn, first_name, last_name, email, phone):
    cursor = None
    try:
        cursor = conn.cursor()
        sql = "INSERT INTO guests (first_name, last_name, email, phone) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (first_name, last_name, email or None, phone))
        conn.commit()
        return "Guest added."
    except mysql.connector.Error as error:
        conn.rollback()
        duplicate = error.errno == errorcode.ER_DUP_ENTRY
        return "A guest with this email already exists." if duplicate else f"Database error: {error}"
    finally:
        if cursor is not None:
            cursor.close()

def list_guests(conn):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT guest_id, first_name, last_name, email, phone FROM guests ORDER BY guest_id")
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        if cursor is not None:
            cursor.close()

def search_guests(conn, keyword):
    cursor = None
    try:
        cursor = conn.cursor()
        pattern = f"%{keyword}%"
        sql = """SELECT guest_id, first_name, last_name, email, phone FROM guests
                 WHERE first_name LIKE %s OR last_name LIKE %s ORDER BY guest_id"""
        cursor.execute(sql, (pattern, pattern))
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        if cursor is not None:
            cursor.close()

def update_guest(conn, guest_id, email, phone):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT guest_id FROM guests WHERE guest_id = %s FOR UPDATE", (guest_id,))
        if cursor.fetchone() is None:
            conn.rollback()
            return "Guest not found."
        cursor.execute("UPDATE guests SET email = %s, phone = %s WHERE guest_id = %s", (email or None, phone, guest_id))
        conn.commit()
        return "Guest updated."
    except mysql.connector.Error as error:
        conn.rollback()
        duplicate = error.errno == errorcode.ER_DUP_ENTRY
        return "A guest with this email already exists." if duplicate else f"Database error: {error}"
    finally:
        if cursor is not None:
            cursor.close()


def delete_guest(conn, guest_id):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM guests WHERE guest_id = %s", (guest_id,))
        if cursor.rowcount == 0:
            conn.rollback()
            return "Guest not found."
        conn.commit()
        return "Guest deleted."
    except mysql.connector.IntegrityError:
        conn.rollback()
        return "Cannot delete: this guest has reservations."
    except mysql.connector.Error as error:
        conn.rollback()
        return f"Database error: {error}"
    finally:
        if cursor is not None:
            cursor.close()
