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
        print("Check-out date must be after check-in date.")
        return

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT guest_id FROM guests WHERE guest_id = %s", (guest_id,))
        if cursor.fetchone() is None:
            conn.rollback()
            print("Guest not found.")
            return

        cursor.execute("SELECT status FROM rooms WHERE room_id = %s", (room_id,))
        room = cursor.fetchone()
        if room is None or room[0] == "Maintenance":
            conn.rollback()
            print("Room not found." if room is None else "Room is under maintenance.")
            return

        cursor.execute(
            """SELECT COUNT(*) FROM reservations WHERE room_id = %s
               AND status = 'Confirmed' AND check_in < %s AND check_out > %s""",
            (room_id, check_out, check_in),
        )
        if cursor.fetchone()[0] > 0:
            conn.rollback()
            print("Room already has a confirmed reservation for these dates.")
            return

        total_price = calculate_total_price(cursor, room_id, check_in, check_out)
        if total_price is None:
            conn.rollback()
            print("Could not find the room's nightly price.")
            return
        cursor.execute(
            """INSERT INTO reservations (guest_id, room_id, check_in, check_out, total_price, status)
               VALUES (%s, %s, %s, %s, %s, 'Confirmed')""",
            (guest_id, room_id, check_in, check_out, total_price),
        )
        conn.commit()
        print(f"Reservation created. Total price: {total_price:.2f}")
    except mysql.connector.Error as error:
        conn.rollback()
        print("Database error:", error)
    finally:
        if cursor is not None:
            cursor.close()


def list_reservations(conn):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT res.reservation_id, g.first_name, g.last_name, r.room_number,
                      res.check_in, res.check_out, res.status, res.total_price
               FROM reservations res JOIN guests g ON g.guest_id = res.guest_id
               JOIN rooms r ON r.room_id = res.room_id ORDER BY res.reservation_id"""
        )
        rows = cursor.fetchall()
        if not rows:
            print("No reservations found.")
            return
        print("ID | Guest | Room | Check-in | Check-out | Status | Total price")
        for reservation_id, first_name, last_name, room_number, check_in, check_out, status, total in rows:
            print(f"{reservation_id} | {first_name} {last_name} | {room_number} | "
                  f"{check_in} | {check_out} | {status} | {total:.2f}")
    except mysql.connector.Error as error:
        print("Database error:", error)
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
            print("Reservation not found." if row is None else "Reservation is already cancelled.")
            return
        cursor.execute("UPDATE reservations SET status = 'Cancelled' WHERE reservation_id = %s", (reservation_id,))
        conn.commit()
        print("Reservation cancelled.")
    except mysql.connector.Error as error:
        conn.rollback()
        print("Database error:", error)
    finally:
        if cursor is not None:
            cursor.close()
