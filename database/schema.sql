-- ============================================================================
-- Library Management System Database Schema
-- PostgreSQL Database
-- ============================================================================

-- Drop existing tables if they exist (for clean setup)
DROP TABLE IF EXISTS book_authors CASCADE;
DROP TABLE IF EXISTS fine CASCADE;
DROP TABLE IF EXISTS reservation CASCADE;
DROP TABLE IF EXISTS loan CASCADE;
DROP TABLE IF EXISTS copy CASCADE;
DROP TABLE IF EXISTS book CASCADE;
DROP TABLE IF EXISTS author CASCADE;
DROP TABLE IF EXISTS publisher CASCADE;
DROP TABLE IF EXISTS staff CASCADE;
DROP TABLE IF EXISTS member CASCADE;
DROP TABLE IF EXISTS branch CASCADE;

-- ============================================================================
-- BRANCH TABLE
-- Library branch locations
-- ============================================================================
CREATE TABLE branch (
    branch_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(15),
    opening_hours VARCHAR(100),
    manager_id INT -- FK to staff, added after staff table creation
);

-- ============================================================================
-- STAFF TABLE
-- Library employees
-- ============================================================================
CREATE TABLE staff (
    staff_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    role VARCHAR(20) CHECK (role IN ('Librarian', 'Manager', 'Assistant')) NOT NULL,
    branch_id INT REFERENCES branch(branch_id) ON DELETE SET NULL,
    hire_date DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Add manager foreign key to branch
ALTER TABLE branch 
ADD CONSTRAINT fk_branch_manager 
FOREIGN KEY (manager_id) REFERENCES staff(staff_id) ON DELETE SET NULL;

-- ============================================================================
-- MEMBER TABLE
-- Library members/patrons
-- ============================================================================
CREATE TABLE member (
    member_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(15),
    address TEXT,
    membership_type VARCHAR(20) CHECK (membership_type IN ('Student', 'Faculty', 'Public')) NOT NULL,
    registration_date DATE NOT NULL DEFAULT CURRENT_DATE,
    expiration_date DATE NOT NULL,
    status VARCHAR(20) CHECK (status IN ('Active', 'Suspended', 'Expired')) DEFAULT 'Active',
    fine_balance DECIMAL(10,2) DEFAULT 0.00
);

-- ============================================================================
-- PUBLISHER TABLE
-- Publishing companies
-- ============================================================================
CREATE TABLE publisher (
    publisher_id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    city VARCHAR(100),
    country VARCHAR(50)
);

-- ============================================================================
-- AUTHOR TABLE
-- Book authors
-- ============================================================================
CREATE TABLE author (
    author_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    birth_year INT,
    nationality VARCHAR(50)
);

-- ============================================================================
-- BOOK TABLE
-- Catalog of book titles
-- ============================================================================
CREATE TABLE book (
    book_id SERIAL PRIMARY KEY,
    isbn VARCHAR(13) UNIQUE,
    title VARCHAR(255) NOT NULL,
    edition VARCHAR(50),
    publication_year INT,
    subject VARCHAR(100),
    description TEXT,
    publisher_id INT REFERENCES publisher(publisher_id) ON DELETE SET NULL
);

-- ============================================================================
-- BOOK_AUTHORS TABLE
-- Many-to-Many junction table
-- ============================================================================
CREATE TABLE book_authors (
    book_id INT REFERENCES book(book_id) ON DELETE CASCADE,
    author_id INT REFERENCES author(author_id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, author_id)
);

-- ============================================================================
-- COPY TABLE
-- Physical copies of books
-- ============================================================================
CREATE TABLE copy (
    copy_id SERIAL PRIMARY KEY,
    book_id INT NOT NULL REFERENCES book(book_id) ON DELETE CASCADE,
    branch_id INT NOT NULL REFERENCES branch(branch_id) ON DELETE CASCADE,
    barcode VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) CHECK (status IN ('Available', 'On Loan', 'Reserved', 'Lost', 'Repair')) DEFAULT 'Available',
    condition VARCHAR(20) CHECK (condition IN ('New', 'Good', 'Fair', 'Poor')) DEFAULT 'Good',
    acquisition_date DATE NOT NULL DEFAULT CURRENT_DATE
);

-- ============================================================================
-- LOAN TABLE
-- Book checkout transactions
-- ============================================================================
CREATE TABLE loan (
    loan_id SERIAL PRIMARY KEY,
    copy_id INT NOT NULL REFERENCES copy(copy_id) ON DELETE CASCADE,
    member_id INT NOT NULL REFERENCES member(member_id) ON DELETE CASCADE,
    staff_id INT REFERENCES staff(staff_id) ON DELETE SET NULL,
    checkout_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    due_date DATE NOT NULL,
    return_date TIMESTAMP,
    renewal_count INT DEFAULT 0
);

-- ============================================================================
-- RESERVATION TABLE
-- Book hold/reservation queue
-- ============================================================================
CREATE TABLE reservation (
    reservation_id SERIAL PRIMARY KEY,
    book_id INT NOT NULL REFERENCES book(book_id) ON DELETE CASCADE,
    member_id INT NOT NULL REFERENCES member(member_id) ON DELETE CASCADE,
    reservation_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) CHECK (status IN ('Pending', 'Ready', 'Fulfilled', 'Cancelled', 'Expired')) DEFAULT 'Pending',
    ready_date TIMESTAMP,
    expiration_date DATE,
    assigned_copy_id INT REFERENCES copy(copy_id) ON DELETE SET NULL
);

-- ============================================================================
-- FINE TABLE
-- Fines and penalties
-- ============================================================================
CREATE TABLE fine (
    fine_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loan(loan_id) ON DELETE CASCADE,
    member_id INT NOT NULL REFERENCES member(member_id) ON DELETE CASCADE,
    fine_type VARCHAR(20) CHECK (fine_type IN ('Overdue', 'Lost', 'Damaged')) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    assessed_date DATE NOT NULL DEFAULT CURRENT_DATE,
    paid_date DATE,
    status VARCHAR(20) CHECK (status IN ('Unpaid', 'Paid', 'Waived')) DEFAULT 'Unpaid'
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================
CREATE INDEX idx_book_title ON book(title);
CREATE INDEX idx_book_isbn ON book(isbn);
CREATE INDEX idx_book_subject ON book(subject);
CREATE INDEX idx_copy_status ON copy(status);
CREATE INDEX idx_copy_branch ON copy(branch_id);
CREATE INDEX idx_loan_member ON loan(member_id);
CREATE INDEX idx_loan_copy ON loan(copy_id);
CREATE INDEX idx_loan_return ON loan(return_date);
CREATE INDEX idx_reservation_member ON reservation(member_id);
CREATE INDEX idx_reservation_book ON reservation(book_id);
CREATE INDEX idx_reservation_status ON reservation(status);
CREATE INDEX idx_fine_member ON fine(member_id);
CREATE INDEX idx_fine_status ON fine(status);
CREATE INDEX idx_member_email ON member(email);
CREATE INDEX idx_staff_email ON staff(email);

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: Available Copies by Branch
CREATE VIEW available_copies AS
SELECT 
    c.copy_id,
    c.barcode,
    b.book_id,
    b.title,
    b.isbn,
    br.branch_id,
    br.name AS branch_name,
    c.status,
    c.condition
FROM copy c
JOIN book b ON c.book_id = b.book_id
JOIN branch br ON c.branch_id = br.branch_id
WHERE c.status = 'Available';

-- View: Current Loans
CREATE VIEW current_loans AS
SELECT 
    l.loan_id,
    l.checkout_date,
    l.due_date,
    m.member_id,
    m.first_name || ' ' || m.last_name AS member_name,
    b.book_id,
    b.title,
    c.copy_id,
    c.barcode,
    br.name AS branch_name,
    CASE 
        WHEN l.due_date < CURRENT_DATE THEN 'Overdue'
        WHEN l.due_date = CURRENT_DATE THEN 'Due Today'
        ELSE 'Active'
    END AS loan_status
FROM loan l
JOIN copy c ON l.copy_id = c.copy_id
JOIN book b ON c.book_id = b.book_id
JOIN member m ON l.member_id = m.member_id
JOIN branch br ON c.branch_id = br.branch_id
WHERE l.return_date IS NULL;

-- View: Member Fine Summary
CREATE VIEW member_fines AS
SELECT 
    m.member_id,
    m.first_name || ' ' || m.last_name AS member_name,
    m.email,
    COUNT(f.fine_id) AS total_fines,
    SUM(CASE WHEN f.status = 'Unpaid' THEN f.amount ELSE 0 END) AS unpaid_amount,
    SUM(f.amount) AS total_amount
FROM member m
LEFT JOIN fine f ON m.member_id = f.member_id
GROUP BY m.member_id, m.first_name, m.last_name, m.email;

-- ============================================================================
-- TABLE COMMENTS
-- ============================================================================
COMMENT ON TABLE book IS 'Catalog of book titles';
COMMENT ON TABLE copy IS 'Physical copies of books';
COMMENT ON TABLE member IS 'Library members/patrons';
COMMENT ON TABLE loan IS 'Book checkout transactions';
COMMENT ON TABLE reservation IS 'Book hold/reservation queue';
COMMENT ON TABLE fine IS 'Fines and penalties';
COMMENT ON TABLE branch IS 'Library branch locations';
COMMENT ON TABLE staff IS 'Library staff members';

