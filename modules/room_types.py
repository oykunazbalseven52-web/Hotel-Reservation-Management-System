import mysql.connector


def add_room_type(conn, type_name, capacity, price_per_night):
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO room_types (type_name, capacity, price_per_night) VALUES (%s, %s, %s)"
        cursor.execute(sql, (type_name, capacity, price_per_night))
        conn.commit()
        print("Room type added.")
    except mysql.connector.Error as err:
        conn.rollback()
        print("Database error:", err)
    finally:
        cursor.close()


def list_room_types(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT type_id, type_name, capacity, price_per_night FROM room_types ORDER BY type_id")
        print(f"{'ID':<5}{'Type':<15}{'Capacity':<10}{'Price':>10}")
        for type_id, type_name, capacity, price in cursor.fetchall():
            print(f"{type_id:<5}{type_name:<15}{capacity:<10}{price:>10}")
    except mysql.connector.Error as err:
        print("Database error:", err)
    finally:
        cursor.close()


def update_room_price(conn, type_id, new_price):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT type_id FROM room_types WHERE type_id = %s", (type_id,))
        if cursor.fetchone() is None:
            print("Room type not found.")
            return
        cursor.execute("UPDATE room_types SET price_per_night = %s WHERE type_id = %s", (new_price, type_id))
        conn.commit()
        print("Room price updated.")
    except mysql.connector.Error as err:
        conn.rollback()
        print("Database error:", err)
    finally:
        cursor.close()
