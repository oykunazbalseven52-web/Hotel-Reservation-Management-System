from datetime import date
from decimal import Decimal, InvalidOperation

from core.database import get_connection
from modules import room_types, rooms, guests, reservations, payments

MENU = """
=== Hotel Reservation Management ===
 1. Add room type          10. Search guests
 2. List room types        11. Update guest
 3. Update room price      12. Create reservation
 4. Add room               13. List reservations
 5. List rooms             14. Cancel reservation
 6. Update room status     15. Record payment
 7. Search available rooms 16. List payments
 8. Add guest              17. Show remaining balance
 9. List guests             0. Exit"""


def main():
    conn = get_connection()
    if conn is None:
        return
    try:
        while True:
            print(MENU)
            choice = input("Choose an option: ").strip()
            try:
                if choice == "1":
                    type_name = input("Type name: ").strip()
                    capacity = int(input("Capacity: "))
                    price = Decimal(input("Price per night: "))
                    if type_name == "":
                        print("Type name cannot be empty.")
                    else:
                        room_types.add_room_type(conn, type_name, capacity, price)
                elif choice == "2":
                    room_types.list_room_types(conn)
                elif choice == "3":
                    type_id = int(input("Room type ID: "))
                    price = Decimal(input("New price per night: "))
                    room_types.update_room_price(conn, type_id, price)
                elif choice == "4":
                    room_number = input("Room number: ").strip()
                    type_id = int(input("Room type ID: "))
                    floor = int(input("Floor: "))
                    if room_number == "":
                        print("Room number cannot be empty.")
                    else:
                        rooms.add_room(conn, room_number, type_id, floor)
                elif choice == "5":
                    rooms.list_rooms(conn)
                elif choice == "6":
                    room_id = int(input("Room ID: "))
                    status = input("New status (Active/Maintenance): ").strip().capitalize()
                    rooms.update_room_status(conn, room_id, status)
                elif choice == "7":
                    check_in = date.fromisoformat(input("Check-in date (YYYY-MM-DD): ").strip())
                    check_out = date.fromisoformat(input("Check-out date (YYYY-MM-DD): ").strip())
                    rooms.search_available_rooms(conn, check_in, check_out)
                elif choice == "8":
                    first_name = input("First name: ").strip()
                    last_name = input("Last name: ").strip()
                    email = input("Email (leave empty if none): ").strip()
                    phone = input("Phone: ").strip()
                    if first_name == "" or last_name == "" or phone == "":
                        print("First name, last name and phone cannot be empty.")
                    else:
                        guests.add_guest(conn, first_name, last_name, email, phone)
                elif choice == "9":
                    guests.list_guests(conn)
                elif choice == "10":
                    keyword = input("First or last name: ").strip()
                    guests.search_guests(conn, keyword)
                elif choice == "11":
                    guest_id = int(input("Guest ID: "))
                    email = input("New email (leave empty if none): ").strip()
                    phone = input("New phone: ").strip()
                    if phone == "":
                        print("Phone cannot be empty.")
                    else:
                        guests.update_guest(conn, guest_id, email, phone)
                elif choice == "12":
                    guest_id = int(input("Guest ID: "))
                    room_id = int(input("Room ID: "))
                    check_in = date.fromisoformat(input("Check-in date (YYYY-MM-DD): ").strip())
                    check_out = date.fromisoformat(input("Check-out date (YYYY-MM-DD): ").strip())
                    reservations.create_reservation(conn, guest_id, room_id, check_in, check_out)
                elif choice == "13":
                    reservations.list_reservations(conn)
                elif choice == "14":
                    reservation_id = int(input("Reservation ID: "))
                    reservations.cancel_reservation(conn, reservation_id)
                elif choice == "15":
                    reservation_id = int(input("Reservation ID: "))
                    amount = Decimal(input("Amount: "))
                    method = input("Payment method (Cash/Card): ").strip().capitalize()
                    payments.record_payment(conn, reservation_id, amount, method)
                elif choice == "16":
                    payments.list_payments(conn)
                elif choice == "17":
                    reservation_id = int(input("Reservation ID: "))
                    balance = payments.get_remaining_balance(conn, reservation_id)
                    if balance is None:
                        print("Reservation not found.")
                    else:
                        print(f"Remaining balance: {balance}")
                elif choice == "0":
                    print("Goodbye.")
                    break
                else:
                    print("Invalid option. Please choose a number from the menu.")
            except (ValueError, InvalidOperation):
                print("Invalid input. Please enter a valid number or date (YYYY-MM-DD).")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
