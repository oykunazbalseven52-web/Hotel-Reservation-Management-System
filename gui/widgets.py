from tkinter import messagebox, ttk


def make_field(parent, text, row):
    ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w")
    entry = ttk.Entry(parent)
    entry.grid(row=row, column=1, sticky="ew")
    return entry


def make_table(parent, columns):
    table = ttk.Treeview(parent, columns=columns, show="headings")
    for column in columns:
        table.heading(column, text=column)
    table.pack(fill="both", expand=True)
    return table


def fill_table(table, rows):
    table.delete(*table.get_children())
    if rows is None:
        messagebox.showerror("Database error", "Could not load data.")
        return
    for row in rows:
        table.insert("", "end", values=row)


def selected_id(table):
    selection = table.selection()
    if not selection:
        return None
    return table.item(selection[0], "values")[0]
