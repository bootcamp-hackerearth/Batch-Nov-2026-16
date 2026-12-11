
-- Step 1: Create and select database

CREATE DATABASE IF NOT EXISTS gym_management;

USE gym_management;


-- ==================================================
-- Step 2: Create MEMBERS table
-- ==================================================

CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(20),
    join_date DATE NOT NULL,
    
    CONSTRAINT chk_member_name
    CHECK (CHAR_LENGTH(TRIM(name)) > 0)
);


-- ==================================================
-- Step 3: Create TRAINERS table
-- ==================================================

CREATE TABLE trainers (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    specialization VARCHAR(100) NOT NULL,
    phone VARCHAR(20),

    CONSTRAINT chk_trainer_name
    CHECK (CHAR_LENGTH(TRIM(name)) > 0)
);


-- ==================================================
-- Step 4: Create CLASS_BOOKINGS table
-- ==================================================

CREATE TABLE class_bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,

    member_id INT NOT NULL,
    trainer_id INT NOT NULL,

    class_name VARCHAR(100) NOT NULL,
    class_datetime DATETIME NOT NULL,

    booking_status VARCHAR(20) NOT NULL DEFAULT 'booked',

    -- Foreign key connecting bookings to members
    CONSTRAINT fk_booking_member
    FOREIGN KEY (member_id)
    REFERENCES members(member_id)
    ON DELETE RESTRICT,

    -- Foreign key connecting bookings to trainers
    CONSTRAINT fk_booking_trainer
    FOREIGN KEY (trainer_id)
    REFERENCES trainers(trainer_id)
    ON DELETE RESTRICT,

    -- A member cannot book two classes at the same time
    CONSTRAINT uq_member_class_time
    UNIQUE (member_id, class_datetime),

    -- Only permitted booking statuses are allowed
    CONSTRAINT chk_booking_status
    CHECK (booking_status IN ('booked', 'attended', 'cancelled')),

    -- Index for searching classes by date and time
    INDEX idx_class_datetime (class_datetime),

    -- Index for finding a trainer's scheduled classes
    INDEX idx_trainer_schedule (trainer_id, class_datetime)
);


-- ==================================================
-- Step 5: DESIGN NOTE
-- ==================================================

/*
DESIGN NOTE:

The schema uses AUTO_INCREMENT integer primary keys
for members, trainers, and class_bookings. This gives
each record a unique and stable identifier.

The class_bookings table connects members and trainers
using foreign keys. Each booking represents one member
attending one trainer's class at a particular date and
time. Email addresses are UNIQUE to prevent duplicate
member and trainer accounts.

ON DELETE RESTRICT is selected for both foreign keys.
This is the riskiest deletion decision because a member
or trainer cannot be deleted while booking records
reference them. This choice protects historical booking
information and prevents accidental loss of records.

Indexes are added on class_datetime and on the
trainer_id and class_datetime combination to improve
class schedule searches.
*/


-- ==================================================
-- Step 6: Verify table structures
-- ==================================================

DESCRIBE members;

DESCRIBE trainers;

DESCRIBE class_bookings;


-- ==================================================
-- Step 7: Verify foreign keys and indexes
-- ==================================================

SHOW CREATE TABLE class_bookings;

SHOW INDEX FROM class_bookings;
