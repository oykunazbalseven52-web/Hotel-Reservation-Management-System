from decimal import InvalidOperation
from tkinter import messagebox, ttk

from gui.room_tabs import read_price, show_result
from gui.widgets import make_field, make_table, fill_table, selected_id
from modules import payments


def read_reservation_id(entry):
    reservation_id = int(entry.get())
    if reservation_id <= 0:
        raise ValueError
    return reservation_id


def build_payment_tab(notebook, conn):
    frame = ttk.Frame(notebook, padding=10)
    notebook.add(frame, text="Payments")
    form = ttk.Frame(frame)
    form.pack(fill="x")
    reservation_entry = make_field(form, "Reservation ID", 0)
    amount_entry = make_field(form, "Amount", 1)
    ttk.Label(form, text="Method").grid(row=2, column=0, sticky="w")
    method_box = ttk.Combobox(form, values=["Cash", "Card"], state="readonly")
    method_box.set("Cash")
    method_box.grid(row=2, column=1, sticky="ew")
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=5)
    table = make_table(frame, ("ID", "Reservation", "Amount", "Date", "Method"))
    for column in table["columns"]:
        table.column(column, width=130)

    def load():
        fill_table(table, payments.list_payments(conn))

    def record():
        try:
            reservation_id = read_reservation_id(reservation_entry)
        except ValueError:
            messagebox.showerror("Error", "Reservation ID must be a positive whole number.")
            return
        try:
            amount = read_price(amount_entry.get())
        except (ValueError, InvalidOperation):
            messagebox.showerror("Error", "Amount must be a positive number.")
            return
        show_result(payments.record_payment(conn, reservation_id, amount, method_box.get()), "Payment recorded.")
        load()

    def delete():
        payment_id = selected_id(table)
        if payment_id is None:
            messagebox.showerror("Error", "Please select a row.")
            return
        if not messagebox.askyesno("Confirm", "Delete the selected payment?"):
            return
        show_result(payments.delete_payment(conn, payment_id), "Payment deleted.")
        load()

    def show_balance():
        try:
            reservation_id = read_reservation_id(reservation_entry)
        except ValueError:
            messagebox.showerror("Error", "Reservation ID must be a positive whole number.")
            return
        balance = payments.get_remaining_balance(conn, reservation_id)
        if balance is None:
            messagebox.showerror("Error", "Could not retrieve balance. Reservation not found or database error.")
            return
        messagebox.showinfo("Balance", f"Remaining balance: {balance}")

    ttk.Button(buttons, text="Record", command=record).pack(side="left")
    ttk.Button(buttons, text="Delete", command=delete).pack(side="left", padx=5)
    ttk.Button(buttons, text="Show Balance", command=show_balance).pack(side="left")
    ttk.Button(buttons, text="Refresh", command=load).pack(side="left", padx=5)
    load()
