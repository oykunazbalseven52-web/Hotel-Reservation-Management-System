# Hotel Reservation Management System

A desktop application for hotel staff to manage room types, rooms, guests, reservations, and payments.
Developed with Python (Tkinter) and MySQL for the COMP337 Database Management Systems course (Term Project Part 2).

Part 1 of the project was a console application. In Part 2 the console menu was replaced by a window with six tabs. The Part 1 version is kept in the git history under the tag `part1`.

## The Six Tabs

Each tab has an input form at the top, a row of buttons, and a table below.

| Tab | What you can do | SQL used |
|---|---|---|
| Room Types | Add a room type, update the price of the selected type | `INSERT`, `UPDATE`, `SELECT` |
| Rooms | Add a room, change the status of the selected room (`Active` / `Maintenance`), delete the selected room, search available rooms between two dates | `INSERT`, `UPDATE`, `DELETE`, `SELECT` with `JOIN` (rooms + room_types) |
| Guests | Add a guest, update the email and phone of the selected guest, delete the selected guest, search guests by first or last name | `INSERT`, `UPDATE`, `DELETE`, `SELECT` with `LIKE` |
| Reservations | Create a reservation (the total price is calculated automatically), cancel the selected reservation, filter by status (`All` / `Confirmed` / `Cancelled`) | `INSERT`, `UPDATE`, `SELECT` with `JOIN` (reservations + guests + rooms) |
| Payments | Record a payment (`Cash` / `Card`), delete the selected payment, show the remaining balance of a reservation | `INSERT`, `DELETE`, `SELECT` |
| Reports | Revenue by room type and payments by method | `JOIN`, `COUNT`, `SUM`, `GROUP BY` |

All values typed by the user are sent to MySQL as query parameters (`%s`), never joined into the SQL text.

## How to Use

- To add a record, fill in the form and press **Add** (or **Create** / **Record**).
- **Update**, **Delete**, and **Cancel** work on the row selected in the table. Click a row first.
- Dates use the format `YYYY-MM-DD`, for example `2027-01-15`.
- Every table reloads after a successful change. **Refresh** (or **Show All**) loads the full list again.
- Successful actions are shown in an information box. Errors and rejected actions are shown in an error box.
- Delete asks for confirmation first.

## Business Rules

- A room cannot have two confirmed reservations with overlapping dates. A new stay can start on the day the previous one ends.
- A room in `Maintenance` cannot be reserved and is not shown in the available room search.
- New rooms are always added as `Active`.
- A payment cannot be larger than the remaining balance, and a cancelled reservation cannot receive payments.
- Reservations are never deleted. They are cancelled, so the history stays in the database.
- A room or a guest that has reservations cannot be deleted. MySQL blocks it with the foreign key, and the application shows a clear message.
- Room types cannot be deleted.

## Technologies

- Python 3 with Tkinter (Tkinter is part of the standard Python installer)
- MySQL 8.0.16 or newer (needed for `CHECK` constraints)
- `mysql-connector-python`
- MySQL Workbench (optional, for running the SQL scripts)

## Project Structure

```text
core/database.py        database connection (reads the environment variables)
database/schema.sql     creates the database and its five tables
database/seed.sql       sample data
database/er_diagram.md  ER diagram
modules/                SQL functions for each table, plus reports.py
gui/                    one file per tab, plus widgets.py (shared form and table helpers)
tests/test_basic.py     automated tests
main.py                 opens the application window
```

## Database Tables

| Table | Description |
|---|---|
| `room_types` | Room categories with capacity and price per night |
| `rooms` | Hotel rooms; each room has one room type |
| `guests` | Guest contact information |
| `reservations` | Bookings of a room by a guest, with dates, total price, and status |
| `payments` | Payments made for a reservation |

All relationships are one-to-many. See [database/er_diagram.md](database/er_diagram.md) for the ER diagram.

## Installation

1. Install Python 3 and MySQL 8.
2. Check that Tkinter works:

   ```bash
   python3 -m tkinter
   ```

   A small test window should open. If you get an error, see [Troubleshooting](#troubleshooting).

3. Open a terminal in the project folder and create a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

4. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

## Database Setup

> ⚠️ **Warning:** `database/schema.sql` starts with `DROP DATABASE IF EXISTS hotel_db`. Running it **deletes the whole `hotel_db` database and all of its data**.
> If you already have data you want to keep, make a backup first (for example with `mysqldump -u root -p hotel_db > backup.sql`).

Run the two scripts in this order, in MySQL Workbench (File → Open SQL Script → Execute) or in a terminal:

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
```

`schema.sql` creates the `hotel_db` database and its five tables. `seed.sql` adds sample data.

## Environment Variables

Database credentials are not stored in the code. Set these variables in the same terminal before running the program:

| Variable | Example |
|---|---|
| `DB_HOST` | `localhost` |
| `DB_USER` | `root` |
| `DB_PASSWORD` | your MySQL password |
| `DB_NAME` | `hotel_db` |

macOS / Linux:

```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=hotel_db
```

Windows (PowerShell):

```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="hotel_db"
```

The variables only last until the terminal is closed. Never commit your password or a `.env` file to GitHub.

## Running the Application

With the virtual environment active and the variables set:

```bash
python main.py
```

The window opens with the six tabs and the tables filled from the database.
If the connection fails (for example a wrong password), an error box appears and the application closes. The detailed error is printed in the terminal.
The application uses one database connection and closes it when you close the window.

## Running the Tests

> ⚠️ **Run the tests only on a separate test database, never on `hotel_db`.**
> The tests add reservations and payments, and they expect fresh sample data.

1. Create a test database named `hotel_test_db` from the same scripts:

   ```bash
   sed 's/hotel_db/hotel_test_db/g' database/schema.sql | mysql -u root -p
   sed 's/hotel_db/hotel_test_db/g' database/seed.sql | mysql -u root -p
   ```

   In MySQL Workbench you can do the same: open each script, replace `hotel_db` with `hotel_test_db` (Edit → Find and Replace), execute it, and close it **without saving**.

2. Point the program to the test database and run the tests from the project folder:

   ```bash
   export DB_NAME=hotel_test_db      # Windows: $env:DB_NAME="hotel_test_db"
   python -m tests.test_basic
   ```

   The expected output is `All checks passed.`

3. To run the tests again, repeat step 1 first. Set `DB_NAME` back to `hotel_db` before using the application.

The tests check the reservation rules (invalid dates, overlapping dates, maintenance rooms), the payment rules (remaining balance, cancelled reservations), the messages returned by these functions, and that a room and a guest with reservations cannot be deleted.

We also tested the application by hand in the GUI: wrong password, invalid input (empty fields, letters in number fields, wrong dates), `CHECK`, `UNIQUE`, and foreign key errors, deleting with and without reservations, searching, filtering, and the reports.

## Troubleshooting

**Tkinter or Tcl/Tk error when starting the application**
(for example `_tkinter.TclError`, `Can't find a usable init.tcl`, or `No module named '_tkinter'`)

This is a problem with the Python installation, not with the project code. The virtual environment was probably created from a Python that has no working Tcl/Tk.

1. Find a Python where `python3 -m tkinter` opens the test window.
   - **macOS:** The installer from python.org includes Tcl/Tk. If you use Homebrew Python, install the matching Tk package, for example `brew install python-tk@3.12` for Python 3.12.
   - **Windows:** Use the installer from python.org and make sure **tcl/tk and IDLE** is checked. To add it later, run the installer again and choose **Modify**.
   - **Linux (Debian/Ubuntu):** `sudo apt install python3-tk`
2. Make sure the variables `TCL_LIBRARY` and `TK_LIBRARY` are not set to an old path (`echo $TCL_LIBRARY` should print nothing).
3. Delete the `.venv` folder and create it again with the working Python, then install the requirements again:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python -m tkinter
   ```

**"Could not connect to the database" error box**

Check that MySQL is running and that `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` are set in the same terminal where you run `python main.py`.

## Team Contributions

| Member | Part | Files |
|---|---|---|
| Öykü Naz Balseven (Student 1) | Room types, rooms, payments, main window | `modules/room_types.py`, `modules/rooms.py`, `modules/payments.py`, `gui/room_tabs.py`, `gui/payment_tab.py`, `main.py` |
| Eylül Özcan (Student 2) | Guests, reservations, reports, shared GUI helpers | `modules/guests.py`, `modules/reservations.py`, `modules/reports.py`, `gui/guest_tab.py`, `gui/reservation_tab.py`, `gui/report_tab.py`, `gui/widgets.py` |

Both members worked together on the tests, this README, and the report.
