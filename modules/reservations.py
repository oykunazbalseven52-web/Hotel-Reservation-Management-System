import mysql.connector


def calculate_total_price(cursor, room_id, check_in, check_out):
    cursor.execute(
        """SELECT rt.price_per_night FROM rooms r
           JOIN room_types rt ON rt.type_id = r.type_id WHERE r.room_id = %s""",
        (room_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return None
    return (check_out - check_in).days * row[0]


def create_reservation(conn, guest_id, room_id, check_in, check_out):
    if check_out <= check_in:
        return "Check-out date must be after check-in date."

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT guest_id FROM guests WHERE guest_id = %s", (guest_id,))
        if cursor.fetchone() is None:
            conn.rollback()
            return "Guest not found."

        cursor.execute("SELECT status FROM rooms WHERE room_id = %s", (room_id,))
        room = cursor.fetchone()
        if room is None or room[0] == "Maintenance":
            conn.rollback()
            return "Room not found." if room is None else "Room is under maintenance."

        cursor.execute(
            """SELECT COUNT(*) FROM reservations WHERE room_id = %s
               AND status = 'Confirmed' AND check_in < %s AND check_out > %s""",
            (room_id, check_out, check_in),
        )
        if cursor.fetchone()[0] > 0:
            conn.rollback()
            return "Room already has a confirmed reservation for these dates."

        total_price = calculate_total_price(cursor, room_id, check_in, check_out)
        if total_price is None:
            conn.rollback()
            return "Could not find the room's nightly price."
        cursor.execute(
            """INSERT INTO reservations (guest_id, room_id, check_in, check_out, total_price, status)
               VALUES (%s, %s, %s, %s, %s, 'Confirmed')""",
            (guest_id, room_id, check_in, check_out, total_price),
        )
        conn.commit()
        return f"Reservation created. Total price: {total_price:.2f}"
    except mysql.connector.Error as error:
        conn.rollback()
        return f"Database error: {error}"
    finally:
        if cursor is not None:
            cursor.close()


def list_reservations(conn, status="All"):
    cursor = None
    try:
        cursor = conn.cursor()
        sql = """SELECT res.reservation_id, g.first_name, g.last_name, r.room_number,
                      res.check_in, res.check_out, res.status, res.total_price
               FROM reservations res JOIN guests g ON g.guest_id = res.guest_id
               JOIN rooms r ON r.room_id = res.room_id"""
        if status == "All":
            cursor.execute(sql + " ORDER BY res.reservation_id")
        else:
            cursor.execute(sql + " WHERE res.status = %s ORDER BY res.reservation_id", (status,))
        return cursor.fetchall()
    except mysql.connector.Error:
        return None
    finally:
        if cursor is not None:
            cursor.close()


def cancel_reservation(conn, reservation_id):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM reservations WHERE reservation_id = %s", (reservation_id,))
        row = cursor.fetchone()
        if row is None or row[0] == "Cancelled":
            conn.rollback()
            return "Reservation not found." if row is None else "Reservation is already cancelled."
        cursor.execute("UPDATE reservations SET status = 'Cancelled' WHERE reservation_id = %s", (reservation_id,))
        conn.commit()
        return "Reservation cancelled."
    except mysql.connector.Error as error:
        conn.rollback()
        return f"Database error: {error}"
    finally:
        if cursor is not None:
            cursor.close()
