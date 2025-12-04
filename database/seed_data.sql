-- ============================================================================
-- Library Management System Sample Data
-- Populates the database with realistic test data
-- ============================================================================
-- WARNING: DEVELOPMENT DATA ONLY - Do not use in production!
-- ============================================================================

-- ============================================================================
-- BRANCHES
-- ============================================================================
INSERT INTO branch (name, address, phone, opening_hours) VALUES
('Central Library', '123 Main St, Cityville, ST 12345', '555-0100', 'Mon-Fri: 8AM-8PM, Sat-Sun: 10AM-6PM'),
('North Branch', '456 Oak Ave, Northtown, ST 12346', '555-0101', 'Mon-Fri: 9AM-7PM, Sat: 10AM-5PM'),
('South Branch', '789 Elm St, Southside, ST 12347', '555-0102', 'Mon-Fri: 9AM-6PM, Sat: 10AM-4PM');

-- ============================================================================
-- STAFF
-- ============================================================================
INSERT INTO staff (first_name, last_name, email, role, branch_id, hire_date) VALUES
('Sarah', 'Johnson', 'sjohnson@library.org', 'Manager', 1, '2020-01-15'),
('Michael', 'Chen', 'mchen@library.org', 'Librarian', 1, '2021-03-10'),
('Emily', 'Davis', 'edavis@library.org', 'Manager', 2, '2019-06-20'),
('James', 'Wilson', 'jwilson@library.org', 'Librarian', 2, '2022-01-05'),
('Lisa', 'Martinez', 'lmartinez@library.org', 'Manager', 3, '2020-09-01'),
('David', 'Brown', 'dbrown@library.org', 'Assistant', 3, '2022-05-15');

-- Update branch managers
UPDATE branch SET manager_id = 1 WHERE branch_id = 1;
UPDATE branch SET manager_id = 3 WHERE branch_id = 2;
UPDATE branch SET manager_id = 5 WHERE branch_id = 3;

-- ============================================================================
-- MEMBERS
-- ============================================================================
INSERT INTO member (first_name, last_name, email, phone, address, membership_type, registration_date, expiration_date, status) VALUES
('John', 'Smith', 'john.smith@email.com', '555-1001', '100 College Dr, Apt 2B', 'Student', '2023-09-01', '2025-09-01', 'Active'),
('Alice', 'Williams', 'alice.w@email.com', '555-1002', '200 University Ave', 'Faculty', '2023-01-15', '2026-01-15', 'Active'),
('Bob', 'Jones', 'bob.jones@email.com', '555-1003', '300 Park Lane', 'Public', '2023-06-10', '2025-06-10', 'Active'),
('Carol', 'Garcia', 'carol.g@email.com', '555-1004', '400 Pine St', 'Student', '2023-09-01', '2025-09-01', 'Active'),
('David', 'Lee', 'david.lee@email.com', '555-1005', '500 Maple Ave', 'Faculty', '2022-08-20', '2026-08-20', 'Active'),
('Emma', 'Taylor', 'emma.t@email.com', '555-1006', '600 Birch Rd', 'Student', '2023-09-01', '2025-09-01', 'Active'),
('Frank', 'Anderson', 'frank.a@email.com', '555-1007', '700 Cedar Ln', 'Public', '2023-04-15', '2025-04-15', 'Active'),
('Grace', 'Thomas', 'grace.t@email.com', '555-1008', '800 Spruce Dr', 'Faculty', '2023-02-01', '2026-02-01', 'Active');

-- ============================================================================
-- PUBLISHERS
-- ============================================================================
INSERT INTO publisher (name, city, country) VALUES
('Penguin Random House', 'New York', 'USA'),
('HarperCollins', 'New York', 'USA'),
('Simon & Schuster', 'New York', 'USA'),
('McGraw-Hill Education', 'New York', 'USA'),
('Pearson', 'London', 'UK'),
('Oxford University Press', 'Oxford', 'UK'),
('Cambridge University Press', 'Cambridge', 'UK'),
('O''Reilly Media', 'Sebastopol', 'USA');

-- ============================================================================
-- AUTHORS
-- ============================================================================
INSERT INTO author (first_name, last_name, birth_year, nationality) VALUES
('George', 'Orwell', 1903, 'British'),
('Jane', 'Austen', 1775, 'British'),
('Mark', 'Twain', 1835, 'American'),
('Harper', 'Lee', 1926, 'American'),
('J.K.', 'Rowling', 1965, 'British'),
('Stephen', 'King', 1947, 'American'),
('Agatha', 'Christie', 1890, 'British'),
('Ernest', 'Hemingway', 1899, 'American'),
('William', 'Shakespeare', 1564, 'British'),
('Charles', 'Dickens', 1812, 'British'),
('Donald', 'Knuth', 1938, 'American'),
('Robert', 'Martin', 1952, 'American'),
('Martin', 'Kleppmann', 1983, 'German');

-- ============================================================================
-- BOOKS
-- ============================================================================
INSERT INTO book (isbn, title, edition, publication_year, subject, description, publisher_id) VALUES
('9780451524935', '1984', '1st', 1949, 'Fiction', 'Dystopian social science fiction novel about totalitarianism', 1),
('9780141439518', 'Pride and Prejudice', '1st', 1813, 'Fiction', 'Romantic novel of manners by Jane Austen', 6),
('9780142437179', 'The Adventures of Tom Sawyer', '1st', 1876, 'Fiction', 'Novel about a boy growing up along the Mississippi River', 1),
('9780061120084', 'To Kill a Mockingbird', '1st', 1960, 'Fiction', 'Novel about racial injustice in the American South', 2),
('9780439708180', 'Harry Potter and the Sorcerer''s Stone', '1st', 1997, 'Fantasy', 'Fantasy novel about a young wizard', 3),
('9781501175466', 'The Shining', '1st', 1977, 'Horror', 'Horror novel set in an isolated hotel', 3),
('9780062073488', 'And Then There Were None', '1st', 1939, 'Mystery', 'Mystery novel about ten strangers on an island', 2),
('9780743273565', 'The Old Man and the Sea', '1st', 1952, 'Fiction', 'Story of an aging Cuban fisherman', 3),
('9780141396316', 'Romeo and Juliet', '1st', 1597, 'Drama', 'Tragic play about two young star-crossed lovers', 6),
('9780141439723', 'Great Expectations', '1st', 1861, 'Fiction', 'Novel about an orphan named Pip and his journey', 6),
('9780201896831', 'The Art of Computer Programming Vol 1', '3rd', 1997, 'Computer Science', 'Comprehensive monograph on algorithms and programming', 5),
('9780132350884', 'Clean Code', '1st', 2008, 'Computer Science', 'Handbook of agile software craftsmanship', 5),
('9780321125217', 'Domain-Driven Design', '1st', 2003, 'Computer Science', 'Tackling complexity in the heart of software', 5),
('9780134685991', 'Effective Java', '3rd', 2018, 'Computer Science', 'Best practices for the Java programming language', 5),
('9781449373320', 'Designing Data-Intensive Applications', '1st', 2017, 'Computer Science', 'The big ideas behind reliable, scalable systems', 8);

-- ============================================================================
-- BOOK-AUTHORS RELATIONSHIPS
-- ============================================================================
INSERT INTO book_authors (book_id, author_id) VALUES
(1, 1),   -- 1984 by Orwell
(2, 2),   -- Pride and Prejudice by Austen
(3, 3),   -- Tom Sawyer by Twain
(4, 4),   -- To Kill a Mockingbird by Lee
(5, 5),   -- Harry Potter by Rowling
(6, 6),   -- The Shining by King
(7, 7),   -- And Then There Were None by Christie
(8, 8),   -- Old Man and the Sea by Hemingway
(9, 9),   -- Romeo and Juliet by Shakespeare
(10, 10), -- Great Expectations by Dickens
(11, 11), -- TAOCP by Knuth
(12, 12), -- Clean Code by Robert Martin
(13, 12), -- DDD by Robert Martin (co-credited for example)
(14, 12), -- Effective Java attributed to Robert Martin for demonstration
(15, 13); -- Designing Data-Intensive Apps by Kleppmann

-- ============================================================================
-- COPIES (Multiple copies across branches)
-- ============================================================================
INSERT INTO copy (book_id, branch_id, barcode, status, condition) VALUES
-- Central Library copies
(1, 1, 'BC1001', 'Available', 'Good'),
(1, 1, 'BC1002', 'Available', 'Good'),
(2, 1, 'BC1003', 'Available', 'Good'),
(3, 1, 'BC1004', 'On Loan', 'Good'),
(4, 1, 'BC1005', 'Available', 'Fair'),
(5, 1, 'BC1006', 'On Loan', 'New'),
(5, 1, 'BC1007', 'Reserved', 'New'),
(6, 1, 'BC1008', 'Available', 'Good'),
(7, 1, 'BC1009', 'Available', 'Good'),
(8, 1, 'BC1010', 'On Loan', 'Fair'),
(11, 1, 'BC1011', 'Available', 'Good'),
(12, 1, 'BC1012', 'On Loan', 'New'),
(13, 1, 'BC1013', 'Available', 'Good'),
-- North Branch copies
(1, 2, 'BC2001', 'Available', 'Good'),
(2, 2, 'BC2002', 'Available', 'Good'),
(3, 2, 'BC2003', 'Available', 'Fair'),
(4, 2, 'BC2004', 'On Loan', 'Good'),
(5, 2, 'BC2005', 'Available', 'New'),
(9, 2, 'BC2006', 'Available', 'Good'),
(10, 2, 'BC2007', 'Available', 'Fair'),
(14, 2, 'BC2008', 'Available', 'New'),
(15, 2, 'BC2009', 'On Loan', 'Good'),
-- South Branch copies
(1, 3, 'BC3001', 'On Loan', 'Fair'),
(2, 3, 'BC3002', 'Available', 'Good'),
(5, 3, 'BC3003', 'Available', 'New'),
(6, 3, 'BC3004', 'Available', 'Good'),
(7, 3, 'BC3005', 'On Loan', 'Good'),
(11, 3, 'BC3006', 'Available', 'Good'),
(12, 3, 'BC3007', 'Available', 'New'),
(13, 3, 'BC3008', 'Available', 'Good');

-- ============================================================================
-- LOANS (Active and historical)
-- ============================================================================
INSERT INTO loan (copy_id, member_id, staff_id, checkout_date, due_date, return_date, renewal_count) VALUES
-- Active loans
(4, 1, 2, CURRENT_TIMESTAMP - INTERVAL '5 days', CURRENT_DATE + INTERVAL '9 days', NULL, 0),
(6, 2, 2, CURRENT_TIMESTAMP - INTERVAL '10 days', CURRENT_DATE + INTERVAL '20 days', NULL, 1),
(10, 3, 2, CURRENT_TIMESTAMP - INTERVAL '3 days', CURRENT_DATE + INTERVAL '11 days', NULL, 0),
(12, 4, 2, CURRENT_TIMESTAMP - INTERVAL '7 days', CURRENT_DATE + INTERVAL '7 days', NULL, 0),
(17, 5, 4, CURRENT_TIMESTAMP - INTERVAL '12 days', CURRENT_DATE + INTERVAL '18 days', NULL, 1),
(23, 6, 6, CURRENT_TIMESTAMP - INTERVAL '2 days', CURRENT_DATE + INTERVAL '12 days', NULL, 0),
(27, 7, 6, CURRENT_TIMESTAMP - INTERVAL '8 days', CURRENT_DATE + INTERVAL '6 days', NULL, 0),
-- Overdue loan (for demonstration)
(22, 8, 4, CURRENT_TIMESTAMP - INTERVAL '20 days', CURRENT_DATE - INTERVAL '6 days', NULL, 0),
-- Returned loans (historical)
(1, 1, 2, CURRENT_TIMESTAMP - INTERVAL '25 days', CURRENT_DATE - INTERVAL '11 days', CURRENT_TIMESTAMP - INTERVAL '10 days', 0),
(2, 2, 2, CURRENT_TIMESTAMP - INTERVAL '30 days', CURRENT_DATE - INTERVAL '16 days', CURRENT_TIMESTAMP - INTERVAL '15 days', 0),
(3, 3, 2, CURRENT_TIMESTAMP - INTERVAL '35 days', CURRENT_DATE - INTERVAL '21 days', CURRENT_TIMESTAMP - INTERVAL '20 days', 1);

-- ============================================================================
-- RESERVATIONS
-- ============================================================================
INSERT INTO reservation (book_id, member_id, reservation_date, status, ready_date, expiration_date, assigned_copy_id) VALUES
(5, 3, CURRENT_TIMESTAMP - INTERVAL '2 days', 'Ready', CURRENT_TIMESTAMP - INTERVAL '1 day', CURRENT_DATE + INTERVAL '2 days', 7),
(1, 4, CURRENT_TIMESTAMP - INTERVAL '1 day', 'Pending', NULL, NULL, NULL),
(12, 6, CURRENT_TIMESTAMP - INTERVAL '3 days', 'Pending', NULL, NULL, NULL);

-- ============================================================================
-- FINES
-- ============================================================================
INSERT INTO fine (loan_id, member_id, fine_type, amount, assessed_date, paid_date, status) VALUES
-- Unpaid overdue fine
(8, 8, 'Overdue', 3.00, CURRENT_DATE - INTERVAL '5 days', NULL, 'Unpaid'),
-- Paid fine (historical)
(9, 1, 'Overdue', 1.50, CURRENT_DATE - INTERVAL '10 days', CURRENT_DATE - INTERVAL '9 days', 'Paid');

-- Update member fine balance
UPDATE member SET fine_balance = 3.00 WHERE member_id = 8;

-- ============================================================================
-- ADDITIONAL HISTORICAL LOANS (for analytics)
-- ============================================================================
INSERT INTO loan (copy_id, member_id, staff_id, checkout_date, due_date, return_date, renewal_count) VALUES
(1, 1, 2, CURRENT_TIMESTAMP - INTERVAL '40 days', CURRENT_DATE - INTERVAL '26 days', CURRENT_TIMESTAMP - INTERVAL '25 days', 0),
(8, 1, 2, CURRENT_TIMESTAMP - INTERVAL '45 days', CURRENT_DATE - INTERVAL '31 days', CURRENT_TIMESTAMP - INTERVAL '30 days', 0),
(2, 2, 2, CURRENT_TIMESTAMP - INTERVAL '50 days', CURRENT_DATE - INTERVAL '36 days', CURRENT_TIMESTAMP - INTERVAL '35 days', 0),
(3, 3, 2, CURRENT_TIMESTAMP - INTERVAL '55 days', CURRENT_DATE - INTERVAL '41 days', CURRENT_TIMESTAMP - INTERVAL '40 days', 0),
(5, 4, 2, CURRENT_TIMESTAMP - INTERVAL '60 days', CURRENT_DATE - INTERVAL '46 days', CURRENT_TIMESTAMP - INTERVAL '45 days', 0);

-- ============================================================================
-- VERIFICATION QUERY
-- ============================================================================
SELECT 'Branches' AS entity, COUNT(*) AS count FROM branch
UNION ALL SELECT 'Staff', COUNT(*) FROM staff
UNION ALL SELECT 'Members', COUNT(*) FROM member
UNION ALL SELECT 'Publishers', COUNT(*) FROM publisher
UNION ALL SELECT 'Authors', COUNT(*) FROM author
UNION ALL SELECT 'Books', COUNT(*) FROM book
UNION ALL SELECT 'Copies', COUNT(*) FROM copy
UNION ALL SELECT 'Loans', COUNT(*) FROM loan
UNION ALL SELECT 'Reservations', COUNT(*) FROM reservation
UNION ALL SELECT 'Fines', COUNT(*) FROM fine;

