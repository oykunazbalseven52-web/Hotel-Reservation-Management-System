USE hotel_db;

INSERT INTO room_types (type_name, capacity, price_per_night) VALUES
('Single', 1, 500.00), ('Double', 2, 800.00), ('Suite', 4, 1500.00);

INSERT INTO rooms (room_number, type_id, floor, status) VALUES
('101', 1, 1, 'Active'), ('102', 1, 1, 'Active'), ('103', 2, 1, 'Active'), ('201', 2, 2, 'Active'),
('202', 2, 2, 'Maintenance'), ('203', 1, 2, 'Active'), ('301', 3, 3, 'Active'), ('302', 3, 3, 'Active');

INSERT INTO guests (first_name, last_name, email, phone) VALUES
('Ali', 'Yilmaz', 'ali.yilmaz@example.com', '5551112233'),
('Ayse', 'Demir', 'ayse.demir@example.com', '5552223344'),
('John', 'Smith', 'john.smith@example.com', '5553334455'),
('Elif', 'Kaya', NULL, '5554445566'),
('Maria', 'Garcia', 'maria.garcia@example.com', '5555556677');

-- total_price = nights * price_per_night
INSERT INTO reservations (guest_id, room_id, check_in, check_out, total_price, status) VALUES
(1, 1, '2027-01-10', '2027-01-13', 1500.00, 'Confirmed'),
(2, 1, '2027-01-13', '2027-01-15', 1000.00, 'Confirmed'),
(3, 3, '2027-01-10', '2027-01-14', 3200.00, 'Confirmed'),
(4, 7, '2027-01-20', '2027-01-22', 3000.00, 'Confirmed'),
(5, 3, '2027-01-12', '2027-01-16', 3200.00, 'Cancelled'),
(1, 4, '2027-02-01', '2027-02-05', 3200.00, 'Confirmed');

INSERT INTO payments (reservation_id, amount, payment_date, payment_method) VALUES
(1, 1000.00, '2026-12-01', 'Card'), (1, 500.00, '2026-12-02', 'Cash'),
(3, 1000.00, '2026-12-02', 'Card'), (4, 1500.00, '2026-12-03', 'Cash');
