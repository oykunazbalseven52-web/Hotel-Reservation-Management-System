# ER Diagram — hotel_db

All relationships are one-to-many. Foreign keys use the MySQL default (`RESTRICT`).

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
        varchar email UK "nullable"
        varchar phone
    }
    ROOM_TYPES {
        int type_id PK
        varchar type_name UK
        int capacity "CHECK > 0"
        decimal price_per_night "CHECK > 0"
    }
    ROOMS {
        int room_id PK
        varchar room_number UK
        int type_id FK
        int floor
        varchar status "Active or Maintenance"
    }
    RESERVATIONS {
        int reservation_id PK
        int guest_id FK
        int room_id FK
        date check_in
        date check_out "CHECK check_out > check_in"
        decimal total_price "CHECK > 0"
        varchar status "Confirmed or Cancelled"
    }
    PAYMENTS {
        int payment_id PK
        int reservation_id FK
        decimal amount "CHECK > 0"
        date payment_date
        varchar payment_method "Cash or Card"
    }
```
