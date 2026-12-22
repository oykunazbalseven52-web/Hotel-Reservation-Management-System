import tkinter as tk
from tkinter import ttk, messagebox

from core.database import get_connection

TAB_NAMES = ["Room Types", "Rooms", "Guests", "Reservations", "Payments", "Reports"]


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
    for name in TAB_NAMES:
        notebook.add(ttk.Frame(notebook), text=name)

    def on_close():
        conn.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
