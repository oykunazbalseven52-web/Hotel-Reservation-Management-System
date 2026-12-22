from datetime import date
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

from gui.widgets import make_field, make_table, fill_table, selected_id
from modules import room_types, rooms


def show_result(message, success_message):
    if message == success_message:
        messagebox.showinfo("Success", message)
    else:
        messagebox.showerror("Error", message)


def read_price(text):
    price = Decimal(text)
    if not price.is_finite() or price <= 0:
        raise ValueError
    return price


def build_room_types_tab(notebook, conn):
    frame = ttk.Frame(notebook, padding=10)
    notebook.add(frame, text="Room Types")
    form = ttk.Frame(frame)
    form.pack(fill="x")
    name_entry = make_field(form, "Type name", 0)
    capacity_entry = make_field(form, "Capacity", 1)
    price_entry = make_field(form, "Price", 2)
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=5)
    table = make_table(frame, ("ID", "Type", "Capacity", "Price"))

    def load():
        fill_table(table, room_types.list_room_types(conn))

    def add():
        type_name = name_entry.get().strip()
        if not type_name:
            messagebox.showerror("Error", "Type name is required.")
            return
        try:
            capacity = int(capacity_entry.get())
            if capacity <= 0:
                raise ValueError
            price = read_price(price_entry.get())
        except (ValueError, InvalidOperation):
            messagebox.showerror("Error", "Capacity must be a positive whole number and price must be a positive number.")
            return
        show_result(room_types.add_room_type(conn, type_name, capacity, price), "Room type added.")
        load()

    def update_price():
        type_id = selected_id(table)
        if type_id is None:
            messagebox.showerror("Error", "Please select a row.")
            return
        try:
            price = read_price(price_entry.get())
        except (ValueError, InvalidOperation):
            messagebox.showerror("Error", "Price must be a positive number.")
            return
        show_result(room_types.update_room_price(conn, type_id, price), "Room price updated.")
        load()

    ttk.Button(buttons, text="Add", command=add).pack(side="left")
    ttk.Button(buttons, text="Update Price", command=update_price).pack(side="left", padx=5)
    ttk.Button(buttons, text="Refresh", command=load).pack(side="left")
    load()


def build_rooms_tab(notebook, conn):
    frame = ttk.Frame(notebook, padding=10)
    notebook.add(frame, text="Rooms")
    form = ttk.Frame(frame)
    form.pack(fill="x")
    number_entry = make_field(form, "Room number", 0)
    type_entry = make_field(form, "Type ID", 1)
    floor_entry = make_field(form, "Floor", 2)
    ttk.Label(form, text="Status").grid(row=3, column=0, sticky="w")
    status_box = ttk.Combobox(form, values=["Active", "Maintenance"], state="readonly")
    status_box.set("Active")
    status_box.grid(row=3, column=1, sticky="ew")
    check_in_entry = make_field(form, "Check-in (YYYY-MM-DD)", 4)
    check_out_entry = make_field(form, "Check-out (YYYY-MM-DD)", 5)
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=5)
    table = make_table(frame, ("ID", "Room", "Type", "Floor", "Status", "Price"))
    for column in table["columns"]:
        table.column(column, width=130)

    def load():
        fill_table(table, rooms.list_rooms(conn))

    def add():
        room_number = number_entry.get().strip()
        if not room_number:
            messagebox.showerror("Error", "Room number is required.")
            return
        try:
            type_id = int(type_entry.get())
            floor = int(floor_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Type ID and floor must be whole numbers.")
            return
        show_result(rooms.add_room(conn, room_number, type_id, floor), "Room added.")
        load()

    def update_status():
        room_id = selected_id(table)
        if room_id is None:
            messagebox.showerror("Error", "Please select a row.")
            return
        show_result(rooms.update_room_status(conn, room_id, status_box.get()), "Room status updated.")
        load()

    def delete():
        room_id = selected_id(table)
        if room_id is None:
            messagebox.showerror("Error", "Please select a row.")
            return
        if not messagebox.askyesno("Confirm", "Delete the selected room?"):
            return
        show_result(rooms.delete_room(conn, room_id), "Room deleted.")
        load()

    def search():
        try:
            check_in = date.fromisoformat(check_in_entry.get().strip())
            check_out = date.fromisoformat(check_out_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Dates must be in YYYY-MM-DD format.")
            return
        if check_out <= check_in:
            messagebox.showerror("Error", "Check-out date must be after check-in date.")
            return
        fill_table(table, rooms.search_available_rooms(conn, check_in, check_out))

    ttk.Button(buttons, text="Add", command=add).pack(side="left")
    ttk.Button(buttons, text="Update Status", command=update_status).pack(side="left", padx=5)
    ttk.Button(buttons, text="Delete", command=delete).pack(side="left")
    ttk.Button(buttons, text="Search Available", command=search).pack(side="left", padx=5)
    ttk.Button(buttons, text="Refresh", command=load).pack(side="left")
    load()
