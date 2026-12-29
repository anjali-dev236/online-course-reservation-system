-- =====================================================================
--  Useful queries for demonstration / viva  (run after schema + sample data)
-- =====================================================================
USE course_reservation_db;

-- 1. Courses that still have seats, soonest first
SELECT course_code, title, available_seats, start_date
FROM courses WHERE status = 'Available' AND available_seats > 0 ORDER BY start_date;

-- 2. Search by name or category (what the "Browse Courses" search does)
SELECT c.course_code, c.title, cat.name AS category
FROM courses c JOIN categories cat ON cat.category_id = c.category_id
WHERE c.title LIKE '%python%' OR cat.name LIKE '%python%';

-- 3. A student's reservation history
SELECT r.reservation_code, c.title, r.status, r.reserved_at
FROM reservations r JOIN courses c ON c.course_id = r.course_id
WHERE r.student_id = 1 ORDER BY r.reserved_at DESC;

-- 4. Integrity check: available seats must equal capacity minus active reservations
SELECT c.course_code, c.max_seats, c.available_seats,
       c.max_seats - COUNT(r.reservation_id) AS expected_available
FROM courses c
LEFT JOIN reservations r ON r.course_id = c.course_id AND r.status IN ('Pending', 'Confirmed')
GROUP BY c.course_id
HAVING c.available_seats <> expected_available;   -- returns no rows when consistent

-- 5. Demonstrate the duplicate-reservation constraint (expected: ERROR 1062 Duplicate entry '1:1')
-- INSERT INTO reservations (reservation_code, student_id, course_id, active_key) VALUES ('RSV-TEST-1', 1, 1, '1:1');

-- 6. Demonstrate the transaction-safe stored procedure
CALL sp_reserve_seat(1, 2, @result);  SELECT @result;   -- RESERVED
CALL sp_reserve_seat(1, 2, @result);  SELECT @result;   -- DUPLICATE
CALL sp_reserve_seat(1, 7, @result);  SELECT @result;   -- FULL
CALL sp_reserve_seat(1, 9, @result);  SELECT @result;   -- NOT_OPEN

-- 7. Reservation statistics by status
SELECT status, COUNT(*) AS total, SUM(amount) AS amount FROM reservations GROUP BY status;
