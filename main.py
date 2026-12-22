import tkinter as tk
from tkinter import ttk, messagebox

from core.database import get_connection
from gui.room_tabs import build_room_types_tab, build_rooms_tab
from gui.guest_tab import build_guest_tab
from gui.reservation_tab import build_reservation_tab
from gui.payment_tab import build_payment_tab
from gui.report_tab import build_report_tab


def main():
    root = tk.Tk()
    root.title("Hotel Reservation Management System")
    root.geometry("900x600")
    conn = get_connection()
    if conn is None:
        root.withdraw()
        messagebox.showerror("Database error", "Could not connect to the database. Check DB_HOST, DB_USER, DB_PASSWORD and DB_NAME.")
        root.destroy()
        return
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)
    build_room_types_tab(notebook, conn)
    build_rooms_tab(notebook, conn)
    build_guest_tab(notebook, conn)
    build_reservation_tab(notebook, conn)
    build_payment_tab(notebook, conn)
    build_report_tab(notebook, conn)

    def on_close():
        conn.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
