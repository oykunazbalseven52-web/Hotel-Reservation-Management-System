from datetime import date
from tkinter import messagebox, ttk

from gui.widgets import fill_table, make_field, make_table, selected_id
from modules import reservations


def show_message(message, success):
    if message.startswith(success):
        messagebox.showinfo("Reservations", message)
    else:
        messagebox.showerror("Reservations", message)


def build_reservation_tab(notebook, conn):
    tab = ttk.Frame(notebook, padding=10)
    notebook.add(tab, text="Reservations")
    form = ttk.Frame(tab)
    form.pack(fill="x")
    guest_id = make_field(form, "Guest ID", 0)
    room_id = make_field(form, "Room ID", 1)
    check_in = make_field(form, "Check-in (YYYY-MM-DD)", 2)
    check_out = make_field(form, "Check-out (YYYY-MM-DD)", 3)
    ttk.Label(form, text="Status filter").grid(row=4, column=0, sticky="w")
    status = ttk.Combobox(form, values=("All", "Confirmed", "Cancelled"), state="readonly")
    status.grid(row=4, column=1, sticky="ew")
    status.current(0)

    def load():
        rows = reservations.list_reservations(conn, status.get())
        if rows is not None:
            rows = [
                (reservation_id, f"{first} {last}", room, start, end, state, total)
                for reservation_id, first, last, room, start, end, state, total in rows
            ]
        fill_table(table, rows)

    def create():
        try:
            guest = int(guest_id.get())
            room = int(room_id.get())
        except ValueError:
            messagebox.showerror("Invalid ID", "Guest ID and Room ID must be integers.")
            return

        start_text = check_in.get().strip()
        end_text = check_out.get().strip()
        try:
            start = date.fromisoformat(start_text)
            end = date.fromisoformat(end_text)
            if start.isoformat() != start_text or end.isoformat() != end_text:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid date", "Enter dates in YYYY-MM-DD format.")
            return
        if end <= start:
            messagebox.showerror("Invalid date", "Check-out must be after check-in.")
            return

        message = reservations.create_reservation(conn, guest, room, start, end)
        show_message(message, "Reservation created.")
        load()

    def cancel():
        reservation_id = selected_id(table)
        if reservation_id is None:
            messagebox.showerror("Reservations", "Please select a row.")
            return
        show_message(reservations.cancel_reservation(conn, reservation_id), "Reservation cancelled.")
        load()

    buttons = ttk.Frame(tab)
    buttons.pack(fill="x", pady=6)
    for text, command in (
        ("Create", create),
        ("Cancel", cancel),
        ("Filter", load),
        ("Refresh", load),
    ):
        ttk.Button(buttons, text=text, command=command).pack(side="left", padx=(0, 4))

    columns = ("ID", "Guest", "Room", "Check-in", "Check-out", "Status", "Total")
    table = make_table(tab, columns)
    for column, width in zip(columns, (55, 170, 85, 115, 115, 105, 100)):
        table.column(column, width=width)
    load()
