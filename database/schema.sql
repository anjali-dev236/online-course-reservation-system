-- =====================================================================
--  Online Course Reservation System (EduReserve)
--  MySQL 8.0 database creation script
--  File   : database/schema.sql
--  Usage  : mysql -u root -p < database/schema.sql
--  Creates: database, application user, 5 tables (3NF), indexes, views,
--           and a transaction-safe stored procedure for seat reservation.
-- =====================================================================

DROP DATABASE IF EXISTS course_reservation_db;
CREATE DATABASE course_reservation_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE course_reservation_db;

-- ---------------------------------------------------------------------
-- Application user (least privilege: DML only, no DDL/GRANT).
-- Change the password and copy it into the project's .env file.
-- ---------------------------------------------------------------------
CREATE USER IF NOT EXISTS 'ocrs_user'@'localhost' IDENTIFIED BY 'Ocrs@2026';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE ON course_reservation_db.* TO 'ocrs_user'@'localhost';
-- The Flask "--init-db" command creates tables itself, so for that step only
-- the user additionally needs CREATE/ALTER/INDEX/DROP/REFERENCES:
GRANT CREATE, ALTER, INDEX, DROP, REFERENCES ON course_reservation_db.* TO 'ocrs_user'@'localhost';
FLUSH PRIVILEGES;

-- ---------------------------------------------------------------------
-- 1. categories
-- ---------------------------------------------------------------------
CREATE TABLE categories (
  category_id   INT           NOT NULL AUTO_INCREMENT,
  name          VARCHAR(60)   NOT NULL,
  description   VARCHAR(255)  NULL,
  CONSTRAINT pk_categories PRIMARY KEY (category_id),
  CONSTRAINT uq_category_name UNIQUE (name)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 2. students
-- ---------------------------------------------------------------------
CREATE TABLE students (
  student_id    INT           NOT NULL AUTO_INCREMENT,
  full_name     VARCHAR(100)  NOT NULL,
  email         VARCHAR(120)  NOT NULL,
  phone         VARCHAR(15)   NULL,
  password_hash VARCHAR(255)  NOT NULL,           -- PBKDF2-SHA256 salted hash, never plain text
  is_active     BOOLEAN       NOT NULL DEFAULT TRUE,
  created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  last_login    DATETIME      NULL,
  CONSTRAINT pk_students PRIMARY KEY (student_id),
  CONSTRAINT uq_student_email UNIQUE (email)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 3. admins
-- ---------------------------------------------------------------------
CREATE TABLE admins (
  admin_id      INT           NOT NULL AUTO_INCREMENT,
  username      VARCHAR(50)   NOT NULL,
  full_name     VARCHAR(100)  NOT NULL,
  email         VARCHAR(120)  NOT NULL,
  password_hash VARCHAR(255)  NOT NULL,
  created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  last_login    DATETIME      NULL,
  CONSTRAINT pk_admins PRIMARY KEY (admin_id),
  CONSTRAINT uq_admin_username UNIQUE (username),
  CONSTRAINT uq_admin_email UNIQUE (email)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 4. courses
-- ---------------------------------------------------------------------
CREATE TABLE courses (
  course_id        INT            NOT NULL AUTO_INCREMENT,
  course_code      VARCHAR(20)    NOT NULL,
  title            VARCHAR(150)   NOT NULL,
  description      TEXT           NOT NULL,
  instructor_name  VARCHAR(100)   NOT NULL,
  category_id      INT            NOT NULL,
  duration_weeks   INT            NOT NULL,
  fee              DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
  level            ENUM('Beginner','Intermediate','Advanced') NOT NULL DEFAULT 'Beginner',
  max_seats        INT            NOT NULL,
  available_seats  INT            NOT NULL,
  start_date       DATE           NOT NULL,
  end_date         DATE           NOT NULL,
  status           ENUM('Available','Full','Upcoming') NOT NULL DEFAULT 'Available',
  created_at       DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT pk_courses PRIMARY KEY (course_id),
  CONSTRAINT uq_course_code UNIQUE (course_code),
  CONSTRAINT fk_course_category FOREIGN KEY (category_id)
      REFERENCES categories (category_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_course_max_seats       CHECK (max_seats > 0),
  CONSTRAINT chk_course_available_seats CHECK (available_seats >= 0 AND available_seats <= max_seats),
  CONSTRAINT chk_course_fee             CHECK (fee >= 0),
  CONSTRAINT chk_course_dates           CHECK (end_date >= start_date),
  CONSTRAINT chk_course_duration        CHECK (duration_weeks > 0)
) ENGINE = InnoDB;

CREATE INDEX idx_course_title    ON courses (title);
CREATE INDEX idx_course_category ON courses (category_id);
CREATE INDEX idx_course_level    ON courses (level);
CREATE INDEX idx_course_status   ON courses (status);

-- ---------------------------------------------------------------------
-- 5. reservations
--    active_key = 'student_id:course_id' while Pending/Confirmed, NULL once
--    Cancelled/Rejected.  The UNIQUE index on it makes a duplicate ACTIVE
--    reservation impossible while keeping the full reservation history
--    (MySQL allows many NULLs in a UNIQUE index).
-- ---------------------------------------------------------------------
CREATE TABLE reservations (
  reservation_id    INT            NOT NULL AUTO_INCREMENT,
  reservation_code  VARCHAR(24)    NOT NULL,
  student_id        INT            NOT NULL,
  course_id         INT            NOT NULL,
  status            ENUM('Pending','Confirmed','Cancelled','Rejected') NOT NULL DEFAULT 'Pending',
  active_key        VARCHAR(40)    NULL,
  amount            DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
  reserved_at       DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  cancelled_at      DATETIME       NULL,
  admin_remarks     VARCHAR(255)   NULL,
  CONSTRAINT pk_reservations PRIMARY KEY (reservation_id),
  CONSTRAINT uq_reservation_code UNIQUE (reservation_code),
  CONSTRAINT uq_reservation_active UNIQUE (active_key),
  CONSTRAINT fk_reservation_student FOREIGN KEY (student_id)
      REFERENCES students (student_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_reservation_course FOREIGN KEY (course_id)
      REFERENCES courses (course_id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB;

CREATE INDEX idx_reservation_student ON reservations (student_id);
CREATE INDEX idx_reservation_course  ON reservations (course_id);
CREATE INDEX idx_reservation_status  ON reservations (status);

-- ---------------------------------------------------------------------
-- Views used for reporting
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_course_availability AS
SELECT c.course_id, c.course_code, c.title, cat.name AS category, c.instructor_name,
       c.max_seats, c.available_seats, (c.max_seats - c.available_seats) AS booked_seats,
       ROUND((c.max_seats - c.available_seats) * 100 / c.max_seats) AS occupancy_pct,
       c.status, c.start_date
FROM courses c JOIN categories cat ON cat.category_id = c.category_id;

CREATE OR REPLACE VIEW vw_reservation_details AS
SELECT r.reservation_code, r.status, r.reserved_at, r.amount,
       s.full_name AS student_name, s.email AS student_email,
       c.course_code, c.title AS course_title
FROM reservations r
JOIN students s ON s.student_id = r.student_id
JOIN courses  c ON c.course_id  = r.course_id;

-- ---------------------------------------------------------------------
-- Stored procedure: transaction-safe seat reservation.
-- Mirrors backend/app/services/reservation_service.py::reserve_course.
-- SELECT ... FOR UPDATE row-locks the course, so two concurrent callers
-- are serialised and only one can take the final seat.
-- ---------------------------------------------------------------------
DELIMITER $$
CREATE PROCEDURE sp_reserve_seat(IN p_student_id INT, IN p_course_id INT, OUT p_result VARCHAR(60))
proc: BEGIN
  DECLARE v_seats INT;
  DECLARE v_status VARCHAR(20);
  DECLARE v_fee DECIMAL(10,2);
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    SET p_result = 'ERROR';
  END;

  START TRANSACTION;
  SELECT available_seats, status, fee INTO v_seats, v_status, v_fee
    FROM courses WHERE course_id = p_course_id FOR UPDATE;

  IF v_seats IS NULL THEN
    ROLLBACK; SET p_result = 'COURSE_NOT_FOUND'; LEAVE proc;
  END IF;
  IF v_status = 'Upcoming' THEN
    ROLLBACK; SET p_result = 'NOT_OPEN'; LEAVE proc;
  END IF;
  IF EXISTS (SELECT 1 FROM reservations WHERE active_key = CONCAT(p_student_id, ':', p_course_id)) THEN
    ROLLBACK; SET p_result = 'DUPLICATE'; LEAVE proc;
  END IF;
  IF v_seats <= 0 THEN
    ROLLBACK; SET p_result = 'FULL'; LEAVE proc;
  END IF;

  UPDATE courses
     SET available_seats = available_seats - 1,
         status = IF(available_seats = 0, 'Full', status)
   WHERE course_id = p_course_id;

  INSERT INTO reservations (reservation_code, student_id, course_id, status, active_key, amount)
  VALUES (CONCAT('RSV-', DATE_FORMAT(NOW(), '%Y%m%d'), '-', UPPER(LEFT(REPLACE(UUID(), '-', ''), 6))),
          p_student_id, p_course_id, 'Pending', CONCAT(p_student_id, ':', p_course_id), v_fee);
  COMMIT;
  SET p_result = 'RESERVED';
END$$
DELIMITER ;
