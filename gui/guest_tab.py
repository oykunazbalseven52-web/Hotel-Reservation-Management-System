from tkinter import messagebox, ttk

from gui.widgets import fill_table, make_field, make_table, selected_id
from modules import guests


def show_message(message, success):
    if message == success:
        messagebox.showinfo("Guests", message)
    else:
        messagebox.showerror("Guests", message)


def build_guest_tab(notebook, conn):
    tab = ttk.Frame(notebook, padding=10)
    notebook.add(tab, text="Guests")
    form = ttk.Frame(tab)
    form.pack(fill="x")
    first_name = make_field(form, "First name", 0)
    last_name = make_field(form, "Last name", 1)
    email = make_field(form, "Email", 2)
    phone = make_field(form, "Phone", 3)
    search_field = make_field(form, "Search", 4)

    def load():
        fill_table(table, guests.list_guests(conn))

    def add():
        first = first_name.get().strip()
        last = last_name.get().strip()
        number = phone.get().strip()
        if not first or not last or not number:
            messagebox.showerror("Required fields", "First name, last name and phone are required.")
            return
        message = guests.add_guest(conn, first, last, email.get().strip(), number)
        show_message(message, "Guest added.")
        load()

    def selected_guest():
        guest_id = selected_id(table)
        if guest_id is None:
            messagebox.showerror("Guests", "Please select a row.")
        return guest_id

    def update():
        guest_id = selected_guest()
        if guest_id is None:
            return
        number = phone.get().strip()
        if not number:
            messagebox.showerror("Required fields", "Phone is required.")
            return
        message = guests.update_guest(conn, guest_id, email.get().strip(), number)
        show_message(message, "Guest updated.")
        load()

    def delete():
        guest_id = selected_guest()
        if guest_id is None:
            return
        if messagebox.askyesno("Delete guest", "Delete the selected guest?"):
            show_message(guests.delete_guest(conn, guest_id), "Guest deleted.")
            load()

    def search():
        fill_table(table, guests.search_guests(conn, search_field.get().strip()))

    buttons = ttk.Frame(tab)
    buttons.pack(fill="x", pady=6)
    for text, command in (
        ("Add", add),
        ("Update", update),
        ("Delete", delete),
        ("Search", search),
        ("Show All", load),
    ):
        ttk.Button(buttons, text=text, command=command).pack(side="left", padx=(0, 4))

    columns = ("ID", "First name", "Last name", "Email", "Phone")
    table = make_table(tab, columns)
    for column, width in zip(columns, (55, 150, 150, 230, 150)):
        table.column(column, width=width)
    load()
