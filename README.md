# Hotel Reservation Management System

A console application for hotel staff to manage guests, room types, rooms, reservations, and payments.
Developed with Python and MySQL for the COMP337 Database Management Systems course (Term Project Part 1).

Main features:

- Add and list room types, update nightly prices
- Add and list rooms, change room status (`Active` / `Maintenance`), search available rooms by date
- Add, list, search, and update guests
- Create, list, and cancel reservations (automatic total price, no overlapping bookings)
- Record and list payments, show the remaining balance of a reservation

## Technologies

- Python 3
- MySQL 8.0.16 or newer (needed for `CHECK` constraints)
- `mysql-connector-python`
- MySQL Workbench (optional, for running the SQL scripts)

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
2. Open a terminal in the project folder and create a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

3. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

## Database Setup

> ⚠️ `database/schema.sql` starts with `DROP DATABASE IF EXISTS hotel_db`. Running it **deletes all data** in `hotel_db`.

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

Never commit your password or a `.env` file to GitHub.

## Running the Application

```bash
python main.py
```

Choose an option from the menu by typing its number. Dates use the format `YYYY-MM-DD`. Choose `0` to exit.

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

   The expected output ends with `All checks passed.`

3. To run the tests again, repeat step 1 first. Set `DB_NAME` back to `hotel_db` before using the application.
