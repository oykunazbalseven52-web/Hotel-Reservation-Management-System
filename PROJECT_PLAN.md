# PROJECT_PLAN.md — Hotel Reservation Management System

> **Read this file before starting any task.** It is the single reference for the students and for any AI agent working on this repository.

---

## 0. Quick Rules for AI Agents (read first)

1. Read this whole file, then inspect the current repository and existing code.
2. Find the task ID you are asked to work on (Section 12) and read its acceptance criteria.
3. Explain the planned changes briefly **in Turkish** and **wait for approval**.
4. Implement **only** the approved task. Do not touch other tasks or the other student's files.
5. Keep code short, simple, and explainable by a third-year student (Section 3).
6. After implementing: explain the code in Turkish, list modified files with **actual line counts**, and report test results and open issues.
7. Mark a task `[x]` only after it has been verified.
8. Stop and wait for approval before the next task.
9. **Never** commit, push, merge, create branches, install packages, or expand scope without explicit approval.
10. If a simpler solution satisfies the same requirement, use the simpler one.
11. If something in this plan is inconsistent or unclear, **report it** — do not silently change the scope.

### 0.1 Who is working with the AI agent

- The student working with Claude Code in this repository is **Student 1 (Öykü Naz Balseven)**.
- Student 1 is responsible for **Room Types, Rooms, Payments, and the Main Menu** (`modules/room_types.py`, `modules/rooms.py`, `modules/payments.py`, `main.py`).
- Do not modify Student 2's files (`core/database.py`, `modules/guests.py`, `modules/reservations.py`) without Student 1's explicit approval. Shared tasks (Section 9) are the only exception.
- At the start of every new session, check the task allocation (Sections 9 and 12) before doing any work.

Language: everything in the repository is **English** (code, comments, SQL, console messages, docs, commit messages). Communication with the students is **Turkish**.

---

## 1. Project Information

| Item | Value |
|---|---|
| Project name | Hotel Reservation Management System |
| Course | COMP337 – Database Management Systems |
| Team size | 2 students |
| Language | Python 3 |
| RDBMS | MySQL 8.0.16 or newer (needed for enforced `CHECK` constraints) |
| DB tool | MySQL Workbench |
| Connector | `mysql-connector-python` |
| IDE | VS Code |
| Version control | GitHub |
| Application type | Console application |
| Current scope | **Part 1 only** — no Part 2, no GUI |
| Part 2 continuity | Part 2 must continue with the **same project topic, database, and programming language** (course requirement) |

Team members (fill in for the report):

| Role | Name | Student ID |
|---|---|---|
| Student 1 — Room and Payment Management | Öykü Naz Balseven | _TBD_ |
| Student 2 — Guest and Reservation Management | _TBD_ | _TBD_ |

---

## 2. Project Objective

A simple console application that lets hotel staff manage **guests, room types, rooms, reservations, and payments**.

This is an academic database project, not a commercial system. The goal is to satisfy the course requirements with code that is short, correct, readable, and easy to explain in the demonstration.

Main operations: add/list room types and update prices; add/list rooms, change room status, and search available rooms by date; add/list/search/update guests; create, list, and cancel reservations with automatic price calculation and overlap prevention; record and list payments and show a reservation's remaining balance.

---

## 3. Coding Principles (mandatory)

Both students must be able to understand and explain every line.

- Beginner-to-intermediate Python and SQL.
- Simple functions, **no classes** unless approved.
- No design patterns, decorators, abstractions, or enterprise architecture.
- No external libraries except `mysql-connector-python`.
- Functions about 10–25 lines where practical.
- Meaningful names. Few comments, no long docstrings.
- **Parameterized queries** (`%s`) for every user-provided value. Never build SQL with f-strings or `+`.
- Use `commit()` after successful changes and `rollback()` on errors.
- Always close cursors and the connection.
- Only the operations listed in Section 7. No full CRUD for every table.
- Never trade correctness, security, readability, or integrity for fewer lines.
- No one-line tricks to shrink code.

### 3.1 Standard function pattern (use everywhere)

`main.py` opens **one** connection at start and closes it on exit. Module functions receive `conn` and follow the same shape:

```text
def some_operation(conn, ...values):
    cursor = conn.cursor()
    try:
        cursor.execute(SQL_WITH_%s, (values...))
        conn.commit()            # only for INSERT/UPDATE
        print("Success message")
    except mysql.connector.Error as err:
        conn.rollback()          # only for INSERT/UPDATE
        print("Database error:", err)
    finally:
        cursor.close()
```

List functions print a simple aligned table using `print()` and f-string padding. No external table libraries.

---

## 4. Code Length Targets

Estimates, not strict limits. If a file needs significantly more, explain why and ask for approval first.

| File | Owner | Estimated lines |
|---|---|---:|
| `modules/room_types.py` | Student 1 | 25–35 |
| `modules/rooms.py` | Student 1 | 40–50 |
| `modules/payments.py` | Student 1 | 35–45 |
| `main.py` | Student 1 | 80–100 (Decision D1) |
| `modules/guests.py` | Student 2 | 35–45 |
| `modules/reservations.py` | Student 2 | 60–80 |
| `core/database.py` | Student 2 | 15–20 |
| `database/schema.sql` | Shared | 50–65 |
| `database/seed.sql` | Shared | 20–30 |
| `tests/test_basic.py` | Shared | 30–50 |

Totals: application Python 290–375 (aim ≈330), SQL 70–95, tests 30–50, whole project ≈390–520 (aim ≈440). Documentation is excluded.

---

## 5. Database Design

Database name: `hotel_db`. Exactly **five** tables. No extra tables without approval.

### 5.1 Tables

**guests**

| Column | Type | Constraints |
|---|---|---|
| guest_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| first_name | VARCHAR(50) | NOT NULL |
| last_name | VARCHAR(50) | NOT NULL |
| email | VARCHAR(100) | UNIQUE (nullable) |
| phone | VARCHAR(20) | NOT NULL |

**room_types**

| Column | Type | Constraints |
|---|---|---|
| type_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| type_name | VARCHAR(50) | UNIQUE, NOT NULL |
| capacity | INT | NOT NULL, CHECK (capacity > 0) |
| price_per_night | DECIMAL(10,2) | NOT NULL, CHECK (price_per_night > 0) |

Examples: Single, Double, Suite.

**rooms**

| Column | Type | Constraints |
|---|---|---|
| room_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| room_number | VARCHAR(10) | UNIQUE, NOT NULL |
| type_id | INT | NOT NULL, FOREIGN KEY → room_types(type_id) |
| floor | INT | NOT NULL |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'Active', CHECK (status IN ('Active','Maintenance')) |

Room status does **not** mean "occupied". Availability is always calculated from reservation dates.

**reservations**

| Column | Type | Constraints |
|---|---|---|
| reservation_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| guest_id | INT | NOT NULL, FOREIGN KEY → guests(guest_id) |
| room_id | INT | NOT NULL, FOREIGN KEY → rooms(room_id) |
| check_in | DATE | NOT NULL |
| check_out | DATE | NOT NULL, CHECK (check_out > check_in) |
| total_price | DECIMAL(10,2) | NOT NULL, CHECK (total_price > 0) |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'Confirmed', CHECK (status IN ('Confirmed','Cancelled')) |

No check-in/check-out status management.

**payments**

| Column | Type | Constraints |
|---|---|---|
| payment_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| reservation_id | INT | NOT NULL, FOREIGN KEY → reservations(reservation_id) |
| amount | DECIMAL(10,2) | NOT NULL, CHECK (amount > 0) |
| payment_date | DATE | NOT NULL |
| payment_method | VARCHAR(20) | NOT NULL, CHECK (payment_method IN ('Cash','Card')) |

No real payment processing.

All `CHECK` and `FOREIGN KEY` constraints are **named** (e.g. `chk_dates`, `fk_rooms_type`) so MySQL error messages show which rule failed. `CHECK (check_out > check_in)` compares two columns, so it is written at **table level**.

Foreign keys use the MySQL default (`RESTRICT`), so a parent row that is referenced cannot be deleted. The app has no delete operations.

### 5.2 Relationships (all one-to-many)

- guests → reservations
- room_types → rooms
- rooms → reservations
- reservations → payments

### 5.3 ER Diagram

```mermaid
erDiagram
    GUESTS ||--o{ RESERVATIONS : makes
    ROOM_TYPES ||--o{ ROOMS : categorizes
    ROOMS ||--o{ RESERVATIONS : booked_in
    RESERVATIONS ||--o{ PAYMENTS : paid_by

    GUESTS {
        int guest_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
    }
    ROOM_TYPES {
        int type_id PK
        varchar type_name UK
        int capacity
        decimal price_per_night
    }
    ROOMS {
        int room_id PK
        varchar room_number UK
        int type_id FK
        int floor
        varchar status
    }
    RESERVATIONS {
        int reservation_id PK
        int guest_id FK
        int room_id FK
        date check_in
        date check_out
        decimal total_price
        varchar status
    }
    PAYMENTS {
        int payment_id PK
        int reservation_id FK
        decimal amount
        date payment_date
        varchar payment_method
    }
```

---

## 6. Business Rules and Where They Are Enforced

| # | Rule | Enforced in |
|---|---|---|
| R1 | Check-out later than check-in | DB `CHECK` + Python check in `reservations.py` (clear message) |
| R2 | Room capacity positive | DB `CHECK` |
| R3 | Nightly price positive | DB `CHECK` |
| R4 | Payment amount positive | DB `CHECK` |
| R5 | Rooms in Maintenance cannot get new reservations | `reservations.py` (`create_reservation`) and excluded in `rooms.search_available_rooms` |
| R6 | No overlapping **Confirmed** reservations for the same room | `reservations.py` query (see 6.1) |
| R7 | Cancelled reservations do not block availability | `status = 'Confirmed'` filter in the overlap condition |
| R8 | A new stay may start on the day another ends | Strict `<` / `>` in the overlap condition |
| R9 | total_price = nights × price_per_night | `reservations.py`, nights = `(check_out - check_in).days` |
| R10 | Price changes do not affect old reservations | total_price is **stored** at creation, never recalculated |
| R11 | Total payments ≤ reservation price | `payments.py` (`record_payment` checks remaining balance first) |
| R12 | Payments reference existing reservations | DB foreign key + "not found" message in `payments.py` |
| R13 | Foreign keys respected | DB foreign keys; errors caught and printed |

`CHECK` constraints cannot compare rows, so R5, R6, R11 must be checked in Python before the INSERT.

### 6.1 Shared overlap condition (use exactly this, in both places)

Two reservations overlap when:

```sql
status = 'Confirmed' AND check_in < :new_check_out AND check_out > :new_check_in
```

- `reservations.py` uses it to count conflicts for one room before inserting.
- `rooms.py` uses it inside `NOT EXISTS (...)` to list free Active rooms for a date range.

The condition is written once in this plan and copied identically into the two queries. Any change must be agreed by both students.

---

## 7. Functional Requirements and Shared Function Interfaces

Every module function receives `conn` as the first argument. Input is collected in `main.py` (see Decision D1). Dates are entered as `YYYY-MM-DD` and converted with `datetime.date.fromisoformat()`.

### Student 1

**modules/room_types.py**
- `add_room_type(conn, type_name, capacity, price_per_night)`
- `list_room_types(conn)`
- `update_room_price(conn, type_id, new_price)`

**modules/rooms.py**
- `add_room(conn, room_number, type_id, floor)` — new rooms start as `Active`
- `list_rooms(conn)` — JOIN with room_types to show type name and price
- `update_room_status(conn, room_id, status)` — only `Active` / `Maintenance`
- `search_available_rooms(conn, check_in, check_out)` — Active rooms with no overlapping Confirmed reservation

**modules/payments.py**
- `record_payment(conn, reservation_id, amount, payment_method)` — rejects if amount > remaining balance or reservation is Cancelled (D3); `payment_date` = `CURDATE()`
- `list_payments(conn)`
- `get_remaining_balance(conn, reservation_id)` — returns `total_price - COALESCE(SUM(amount), 0)`, or `None` if reservation not found

**main.py**
- Opens the connection, shows the menu in a loop, reads input, calls module functions, closes the connection on exit.
- Catches `ValueError` for invalid numbers/dates and shows a message instead of crashing.

### Student 2

**core/database.py**
- `get_connection()` — reads credentials from environment variables (D4) and returns a connection, or prints an error and returns `None`.

**modules/guests.py**
- `add_guest(conn, first_name, last_name, email, phone)` — empty email stored as `NULL`
- `list_guests(conn)`
- `search_guests(conn, keyword)` — `first_name LIKE %s OR last_name LIKE %s` (D2)
- `update_guest(conn, guest_id, email, phone)` (D2)

**modules/reservations.py**
- `create_reservation(conn, guest_id, room_id, check_in, check_out)` — validates dates, checks room exists and is Active, checks overlap, calculates total price, inserts, prints the total
- `list_reservations(conn)` — JOIN with guests and rooms
- `cancel_reservation(conn, reservation_id)` — sets status to `Cancelled`
- `calculate_total_price(cursor, room_id, check_in, check_out)` — returns nights × price_per_night

### Main menu (single flat menu)

```text
=== Hotel Reservation Management ===
 1. Add room type          10. Search guests
 2. List room types        11. Update guest
 3. Update room price      12. Create reservation
 4. Add room               13. List reservations
 5. List rooms             14. Cancel reservation
 6. Update room status     15. Record payment
 7. Search available rooms 16. List payments
 8. Add guest              17. Show remaining balance
 9. List guests             0. Exit
```

---

## 8. Project Structure

```text
Hotel-Reservation-Management-System/
├── core/
│   └── database.py
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── er_diagram.md     # Mermaid ER diagram for the report
├── modules/
│   ├── room_types.py
│   ├── rooms.py
│   ├── payments.py
│   ├── guests.py
│   └── reservations.py
├── tests/
│   └── test_basic.py
├── main.py
├── requirements.txt      # mysql-connector-python
├── .gitignore            # __pycache__/, .venv/, .env, *.log
├── README.md
└── PROJECT_PLAN.md
```

No extra layers, config systems, services, repositories, or controllers. Database credentials are **never** written in source code.

---

## 9. Team Responsibilities

| Area | Student 1 (Room & Payment) | Student 2 (Guest & Reservation) | Shared |
|---|---|---|---|
| Tables | room_types, rooms, payments | guests, reservations | Design, keys, constraints |
| Files | room_types.py, rooms.py, payments.py, main.py | guests.py, reservations.py, database.py | schema.sql, seed.sql, tests, README, report |
| Logic | Availability search, balance calculation | Date validation, overlap prevention, price calculation | Overlap condition (6.1), function interfaces (7) |
| Est. code | 180–230 lines | 110–145 lines | 100–145 lines (SQL + tests) |

Each student writes sample data and basic tests for their own tables. Both students must be able to explain the whole project, not only their own part.

---

## 10. GitHub Workflow

- Branches: `main`, `feature/room-payments` (Student 1), `feature/guest-reservations` (Student 2).
- No direct commits to `main`. Merge through pull requests reviewed by the other student.
- `schema.sql` must be agreed and merged to `main` **before** independent module work starts.
- Shared files (`schema.sql`, `seed.sql`, `tests/`, `README.md`) are changed only after telling the other student.
- Do not edit the other student's files without approval.
- Short English commit messages, e.g. `Add room availability search`, `Fix overlap check for cancelled reservations`.
- Never commit passwords, `.env` files, or other secrets.

---

## 11. Official Course Requirements vs. Project Decisions

> ✅ Verified against the COMP337 Term Project Part 1 PDF on 2026-12-03: all eight official tasks below match the PDF, and the submission requirements are covered in Section 13. The PDF also requires Part 2 to continue with the same project topic, database, and programming language.

### 11.1 Official Part 1 tasks

| # | Official task | How this project satisfies it | Task |
|---|---|---|---|
| 1 | Describe purpose and main operations | Section 2 + README + report | T8.1, T8.2 |
| 2 | ≥5 related tables with PK, FK, integrity constraints | 5 tables, 4 FKs, UNIQUE, NOT NULL, CHECK | T3.1 |
| 3 | Sufficient sample data | `seed.sql` | T3.2 |
| 4 | Install connector, connect to DB | `requirements.txt`, `database.py` | T4.1 |
| 5 | Execute a SELECT and display results clearly | All `list_*` functions, availability search | T5.1–T5.5 |
| 6 | Accept user input and run a parameterized query | Every menu operation (e.g. guest search) | T5.4, T6.1 |
| 7 | At least one INSERT/UPDATE/DELETE from the program | Add guest/room/reservation/payment, update price/status, cancel | T5.1–T5.5 |
| 8 | Handle DB errors and release resources | try/except/finally pattern, rollback, close cursor/connection | All |

### 11.2 Our own project decisions (not required by the course)

Hotel topic; exactly 5 tables; Python console app; MySQL 8; flat menu; overlap prevention; stored total price; payment limit check; room statuses Active/Maintenance; reservation statuses Confirmed/Cancelled; line-count targets; branch names.

---

## 12. Development Phases and Tasks

Legend: S1 = Student 1, S2 = Student 2, Both = shared.

### Phase 1 — Project Planning

- [ ] **T1.1 — Approve plan and resolve open decisions** · Both · Depends: — 
  Read this plan, verify Section 11.1 against the course PDF, and answer the decisions in Section 15.
  *Accept:* All decisions answered and recorded in this file.
  *Status:* Course PDF check completed on 2026-12-03 (D9). Decisions D1–D8, D10, D11 approved by Student 1; confirmation by Student 2 still pending, so the task is not marked done.
- [ ] **T1.2 — Repository setup** · Both · Depends: T1.1
  Create folder structure, `.gitignore`, `requirements.txt`, empty README, and the two feature branches.
  *Accept:* Structure matches Section 8; no secrets in the repo. *Size:* ~10 lines.
  *Status:* Folders, empty files, and `requirements.txt` created. `README.md` and `.gitignore` already existed and were kept unchanged. Feature branches not created yet (waiting for approval).

### Phase 2 — Database Design and ER Diagram

- [ ] **T2.1 — Finalize ER diagram and constraints** · Both · Depends: T1.1
  Confirm Section 5 and the overlap condition 6.1; export the diagram (Mermaid or MySQL Workbench) for the report.
  *Accept:* Both students agree; diagram image saved for the report.
  *Status:* Mermaid diagram written in `database/er_diagram.md` (matches `schema.sql`). Image export for the report and Student 2 agreement still pending.

### Phase 3 — Schema and Sample Data

- [x] **T3.1 — schema.sql** · Both (S1: room_types, rooms, payments; S2: guests, reservations) · Depends: T2.1
  `DROP DATABASE IF EXISTS`, `CREATE DATABASE hotel_db`, `USE`, five `CREATE TABLE` statements in FK order.
  *Accept:* Runs without errors in MySQL Workbench; inserting invalid data (negative price, check_out ≤ check_in, wrong status) is rejected. *Size:* 50–65 lines.
  *Verified 2026-12-03:* 56 lines. Tested on MySQL 8.0.33 (command-line client, not Workbench): runs without errors and can be re-run; all 12 invalid inserts/deletes rejected (CHECK, UNIQUE, FK).
- [x] **T3.2 — seed.sql** · Both · Depends: T3.1
  3 room types, ~8 rooms (at least one in Maintenance), ~5 guests, ~6 reservations (at least one Cancelled), ~4 payments (one reservation fully paid, one partly paid). Use multi-row INSERTs.
  *Accept:* Runs after schema.sql; data respects every rule in Section 6. *Size:* 20–30 lines.
  *Verified 2026-12-03:* 28 lines. Counts 3/8/5/6/4; no total_price mismatch (R9), no Confirmed overlap (R6), no booking on the Maintenance room (R5); reservation 1 fully paid, 3 and 4 partly paid (R11).

### Phase 4 — Database Connection

- [ ] **T4.1 — core/database.py** · S2 · Depends: T3.1
  `get_connection()` using environment variables; prints a clear message on failure.
  *Accept:* Connects with correct credentials; wrong password prints an error instead of a traceback. *Size:* 15–20 lines.

### Phase 5 — Independent Module Development

- [x] **T5.1 — room_types.py** · S1 · Depends: T4.1
  *Accept:* Add/list/update price work; non-positive price shows an error; old reservation totals unchanged after a price update. *Size:* 25–35.
  *Verified 2026-12-03:* 45 lines (approved by Student 1; extra lines = "room type not found" check). Tested end-to-end with `mysql-connector-python` on MySQL 8.0.33 against fresh schema + seed.
- [x] **T5.2 — rooms.py (incl. availability search)** · S1 · Depends: T4.1
  *Accept:* Add/list/update status work; search excludes Maintenance rooms and rooms with overlapping Confirmed reservations; Cancelled reservations and same-day check-out do not block. *Size:* 40–50.
  *Verified 2026-12-03:* All acceptance scenarios passed end-to-end. 68 lines (approved by Student 1; extra lines = try/except/finally in four functions, readable search query, "not found" and date checks).
- [x] **T5.3 — payments.py (incl. balance)** · S1 · Depends: T4.1
  *Accept:* Payment recorded and listed; amount above remaining balance rejected; non-existing reservation rejected; balance correct with zero, partial, and full payments. *Size:* 35–45.
  *Verified 2026-12-03:* 58 lines (target is not strict, per Student 1). Tested end-to-end: not found, Cancelled (D3), over-balance, zero/negative amount, wrong method rejected; partial and exact full payments accepted; balances correct.
- [ ] **T5.4 — guests.py** · S2 · Depends: T4.1
  *Accept:* Add/list/search/update work; duplicate email shows a clear error; search uses a parameterized `LIKE`. *Size:* 35–45.
- [ ] **T5.5 — reservations.py** · S2 · Depends: T4.1
  *Accept:* Invalid dates rejected; Maintenance room rejected; overlap rejected; same-day start allowed; Cancelled reservations do not block; total price = nights × price; cancel works. *Size:* 60–80.

### Phase 6 — Console Menu and Integration

- [x] **T6.1 — main.py** · S1 · Depends: T5.1–T5.5
  Menu from Section 7, input reading, calls to modules, `ValueError` handling, connection closed on exit.
  *Accept:* Every menu item works end-to-end; bad input never crashes the program. *Size:* see D1.
  *Verified 2026-12-03:* Full integration test passed after both branches were merged: all 17 menu items work end-to-end against a fresh `schema.sql` + `seed.sql`; bad input never crashes the program; connection is closed on exit. `main.py` is 120 lines after T7.3 (empty-field checks).
- [x] **T6.2 — Merge and integrate** · Both · Depends: T6.1
  Pull requests from both feature branches into `main`, review each other's code.
  *Accept:* `main` runs the full app from a fresh `schema.sql` + `seed.sql`.
  *Verified 2026-12-03:* PR #1 and PR #2 merged into `main` without conflicts; no missing files; all `main.py` calls match the Section 7 interfaces; full app runs from a fresh `schema.sql` + `seed.sql`.

### Phase 7 — Basic Testing and Bug Fixes

- [x] **T7.1 — tests/test_basic.py** · Both · Depends: T6.2
  Plain `assert`-based script (no framework) run against freshly seeded data, covering the business-rule scenarios that are easy to automate: overlap, cancelled not blocking, same-day start, maintenance, payment over limit, remaining balance.
  Run from the project root with `python -m tests.test_basic` (D10).
  *Accept:* `python -m tests.test_basic` prints all checks passed. *Size:* 30–50.
  *Verified 2026-12-03:* 52 lines, 14 asserts (invalid dates, overlap, same-day start, cancelled not blocking, maintenance, balances 0/partial/unknown, over-balance payment, cancelled payment, valid payment). Prints "All checks passed." on fresh data; stops with a clear message if the data is not fresh. A deliberately broken overlap check made the test fail, as expected. **Run it only on a fresh or test database: it adds rows.**
- [x] **T7.2 — Manual test checklist** · Both · Depends: T6.2
  Run the remaining scenarios from Section 14 by hand through the menu and note results.
  *Accept:* Every scenario in Section 14 marked passed.
  *Verified 2026-12-03:* All Section 14 scenarios passed through the menu on a temporary database (inputs given by script, not typed by hand): connection, wrong password, adding/listing, updating price/status/guest, FK violation (room with type 99; payment for reservation 9999), invalid menu input, invalid numbers and dates.
- [x] **T7.3 — Bug fixes** · Owner of the file · Depends: T7.1, T7.2
  *Accept:* All found bugs fixed and retested.
  *Verified 2026-12-03:* Fixed and retested D12–D14 (Section 15). All earlier tests re-run and passed.

### Phase 8 — Report and Demonstration

- [ ] **T8.1 — README.md** · Both · Depends: T6.2
  Setup steps (install MySQL, run scripts, set environment variables, `pip install -r requirements.txt`, `python main.py`).
  *Accept:* A classmate can run the project from the README alone.
- [ ] **T8.2 — Final report and screenshots** · Both · Depends: T7.3
  Items from Section 13.
  *Accept:* Every checklist item in Section 13 ticked.
- [ ] **T8.3 — Demonstration preparation** · Both · Depends: T8.2
  Each student practices explaining the database design, their own modules, and the other student's modules.
  *Accept:* Both students can answer "why" questions about any file.

---

## 13. Submission Checklist

- [ ] Source code
- [ ] Database creation script (`schema.sql`)
- [ ] Sample data script (`seed.sql`)
- [ ] Short project report
- [ ] Team member names and student IDs
- [ ] Selected project topic
- [ ] Selected programming language and RDBMS
- [ ] Schema diagram showing tables, PKs, and FKs
- [ ] Screenshot: database connectivity
- [ ] Screenshot: query results (SELECT)
- [ ] Screenshot: a modification operation (INSERT/UPDATE)
- [ ] Brief instructions for running the program
- [ ] Both students attend the demonstration

---

## 14. Testing Strategy

Keep it simple. Automated (T7.1) for business rules; manual (T7.2) for the rest.

| Scenario | How |
|---|---|
| Successful database connection | Manual |
| Adding and retrieving records | Manual |
| Updating records (price, status, guest) | Manual |
| Invalid reservation dates | Automated |
| Overlapping reservations rejected | Automated |
| Cancelled reservations do not block | Automated |
| Same-day check-in after check-out allowed | Automated |
| Maintenance room cannot be reserved | Automated |
| Valid and invalid payments | Automated |
| Remaining balance calculation | Automated |
| Foreign key violation (e.g. payment for reservation 9999) | Manual |
| Wrong DB password / invalid menu input | Manual |

Tests run against data from a fresh `schema.sql` + `seed.sql`. Re-run both scripts before testing.

---

## 15. Open Decisions and Reported Issues (answer in T1.1)

These were found while writing the plan. D1–D8, D10 and D11 were approved by Student 1 on 2026-12-03 (Student 2 confirmation pending); the approved decision is the recommendation in each row. D9 was verified on 2026-12-03.

| ID | Issue | Recommendation | Status |
|---|---|---|---|
| **D1** | `main.py` estimate (40–60 lines) is **too low** for 17 menu items if `main.py` reads all inputs (≈2–4 `input()` lines per item). Realistic: **80–100 lines**. Alternative: put `input()` calls inside module functions, which keeps `main.py` near 50 lines but makes modules harder to test. | Keep input in `main.py` (modules stay testable and simple) and accept ~80–100 lines. Total Python then ≈ 290–375 (see Section 4). | Approved by Student 1 |
| **D2** | "Search for a guest" and "Update guest information" do not say which fields. | Search by first or last name (`LIKE`); update email and phone only. | Approved by Student 1 |
| **D3** | Not defined: can a Cancelled reservation receive payments? What happens to payments when a reservation is cancelled? | Block new payments for Cancelled reservations; existing payments stay as records (no refunds — out of scope). | Approved by Student 1 |
| **D4** | "Credentials outside source code" with no config system and no extra libraries. | Read `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` with `os.environ.get()` (standard library). Document how to set them in the README. | Approved by Student 1 |
| **D5** | Not defined: what happens to existing future reservations when a room is set to Maintenance. | Do nothing to them; Maintenance only blocks **new** reservations. Mention this in the report. | Approved by Student 1 |
| **D6** | Overlap check + INSERT are two separate steps; two users at the same time could double-book. | Acceptable for a single-user console demo. Mention as a known limitation in the report (optional fix later: `SELECT ... FOR UPDATE`). | Approved by Student 1 |
| **D7** | The overlap rule appears in two modules owned by different students. | Use the identical condition from Section 6.1 in both queries; no cross-module helper. | Approved by Student 1 |
| **D8** | 10 test scenarios in 30–50 lines is tight. | Automate only the business-rule scenarios (Section 14); test the rest manually. | Approved by Student 1 |
| **D9** | Course PDF and existing repository were not available when this plan was written. | Verify Section 11.1 against the PDF and adjust the structure to the real repository in T1.1. | Verified (2026-12-03): Section 11.1 and the submission requirements match the PDF; repository structure created in T1.2 |
| **D10** | `python tests/test_basic.py` cannot import `modules`, because Python only searches the `tests/` folder. | Run tests from the project root with `python -m tests.test_basic`. | Approved by Student 1 |
| **D11** | In the menu, "Search guests" was item 17, separated from the other guest items. | Reorder the menu so related operations are grouped (rooms 1–7, guests 8–11, reservations 12–14, payments 15–17). | Approved by Student 1 |
| **D12** | `get_connection()` connected without a database when `DB_NAME` was missing, and the default isolation level (REPEATABLE READ) kept an old snapshot, so changes made in MySQL Workbench were not visible until the app committed. | `core/database.py`: stop with a clear message if `DB_NAME` is missing; show the real error on connection failure; set `SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED` after connecting (commit/rollback logic unchanged). | Fixed (T7.3) |
| **D13** | Required text fields (type name, room number, first/last name, phone) could be saved as empty strings; `NOT NULL` does not block `''`. | Check for empty values in `main.py` before calling the module. | Fixed (T7.3) |
| **D14** | `guests.py` and `reservations.py` printed "Could not ..." and hid the database error. | Use the standard `print("Database error:", error)`; keep the clear duplicate-email message. | Fixed (T7.3) |

---

## 16. Out of Scope

Part 2 · GUI · web app · REST API · authentication · employee management · user roles · real payment processing · invoices · email notifications · Docker · ORM frameworks · advanced architecture · additional tables · check-in/check-out status management · delete operations · refunds.
