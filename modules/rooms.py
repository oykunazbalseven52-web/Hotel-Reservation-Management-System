import mysql.connector


def add_room(conn, room_number, type_id, floor):
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO rooms (room_number, type_id, floor) VALUES (%s, %s, %s)"
        cursor.execute(sql, (room_number, type_id, floor))
        conn.commit()
        print("Room added.")
    except mysql.connector.Error as err:
        conn.rollback()
        print("Database error:", err)
    finally:
        cursor.close()


def list_rooms(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("""SELECT r.room_id, r.room_number, t.type_name, r.floor, r.status, t.price_per_night
                          FROM rooms r JOIN room_types t ON r.type_id = t.type_id ORDER BY r.room_number""")
        print(f"{'ID':<5}{'Room':<8}{'Type':<12}{'Floor':<7}{'Status':<13}{'Price':>10}")
        for room_id, room_number, type_name, floor, status, price in cursor.fetchall():
            print(f"{room_id:<5}{room_number:<8}{type_name:<12}{floor:<7}{status:<13}{price:>10}")
    except mysql.connector.Error as err:
        print("Database error:", err)
    finally:
        cursor.close()


def update_room_status(conn, room_id, status):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT room_id FROM rooms WHERE room_id = %s", (room_id,))
        if cursor.fetchone() is None:
            print("Room not found.")
            return
        cursor.execute("UPDATE rooms SET status = %s WHERE room_id = %s", (status, room_id))
        conn.commit()
        print("Room status updated.")
    except mysql.connector.Error as err:
        conn.rollback()
        print("Database error:", err)
    finally:
        cursor.close()


def search_available_rooms(conn, check_in, check_out):
    if check_out <= check_in:
        print("Check-out date must be after check-in date.")
        return
    cursor = conn.cursor()
    try:
        sql = """SELECT r.room_id, r.room_number, t.type_name, t.capacity, t.price_per_night
                 FROM rooms r JOIN room_types t ON r.type_id = t.type_id
                 WHERE r.status = 'Active' AND NOT EXISTS (
                     SELECT 1 FROM reservations res WHERE res.room_id = r.room_id
                     AND res.status = 'Confirmed' AND res.check_in < %s AND res.check_out > %s)
                 ORDER BY r.room_number"""
        cursor.execute(sql, (check_out, check_in))
        print(f"{'ID':<5}{'Room':<8}{'Type':<12}{'Capacity':<10}{'Price':>10}")
        for room_id, room_number, type_name, capacity, price in cursor.fetchall():
            print(f"{room_id:<5}{room_number:<8}{type_name:<12}{capacity:<10}{price:>10}")
    except mysql.connector.Error as err:
        print("Database error:", err)
    finally:
        cursor.close()
