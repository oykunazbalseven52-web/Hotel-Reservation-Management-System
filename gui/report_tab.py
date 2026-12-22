from tkinter import ttk

from gui.widgets import fill_table, make_table
from modules import reports


def build_report_tab(notebook, conn):
    tab = ttk.Frame(notebook, padding=10)
    notebook.add(tab, text="Reports")

    def load():
        fill_table(revenue_table, reports.revenue_by_room_type(conn))
        fill_table(payments_table, reports.payments_by_method(conn))

    refresh = ttk.Button(tab, text="Refresh", command=load)
    refresh.pack(anchor="w", pady=(0, 6))

    revenue = ttk.LabelFrame(tab, text="Revenue by Room Type", padding=6)
    revenue.pack(fill="both", expand=True, pady=(0, 6))
    revenue_table = make_table(revenue, ("Room type", "Reservations", "Revenue"))

    payments = ttk.LabelFrame(tab, text="Payments by Method", padding=6)
    payments.pack(fill="both", expand=True)
    payments_table = make_table(payments, ("Method", "Payments", "Total"))

    load()
