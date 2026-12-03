import mysql.connector
from mysql.connector import errorcode

def _show_guests(cursor):
    rows = cursor.fetchall()
    if not rows:
        print("No guests found.")
        return
    print(f"{'ID':<7} | {'First name':<16} | {'Last name':<16} | {'Email':<32} | Phone")
    for guest_id, first_name, last_name, email, phone in rows:
        print(f"{guest_id:<7} | {first_name:<16} | {last_name:<16} | {email or '-':<32} | {phone}")

def add_guest(conn, first_name, last_name, email, phone):
    cursor = None
    try:
        cursor = conn.cursor()
        sql = "INSERT INTO guests (first_name, last_name, email, phone) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (first_name, last_name, email or None, phone))
        conn.commit()
        print("Guest added.")
    except mysql.connector.Error as error:
        conn.rollback()
        duplicate = error.errno == errorcode.ER_DUP_ENTRY
        print("A guest with this email already exists." if duplicate else f"Database error: {error}")
    finally:
        if cursor is not None:
            cursor.close()

def list_guests(conn):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT guest_id, first_name, last_name, email, phone FROM guests ORDER BY guest_id")
        _show_guests(cursor)
    except mysql.connector.Error as error:
        print("Database error:", error)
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
        _show_guests(cursor)
    except mysql.connector.Error as error:
        print("Database error:", error)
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
            print("Guest not found.")
            return
        cursor.execute("UPDATE guests SET email = %s, phone = %s WHERE guest_id = %s", (email or None, phone, guest_id))
        conn.commit()
        print("Guest updated.")
    except mysql.connector.Error as error:
        conn.rollback()
        duplicate = error.errno == errorcode.ER_DUP_ENTRY
        print("A guest with this email already exists." if duplicate else f"Database error: {error}")
    finally:
        if cursor is not None:
            cursor.close()
