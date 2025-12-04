# Library Management System (LBMS) - Setup Guide

A comprehensive web-based library management system built with Flask and PostgreSQL.

## Features

- **Catalog Management**: Add, edit, delete books and manage physical copies across branches
- **Member Management**: Register members, track borrowing history, manage accounts
- **Circulation**: Checkout, return, and renew books with automatic due date calculation
- **Reservations**: Place holds with FIFO queue and automatic copy assignment
- **Fines**: Automated overdue fines ($0.50/day, $10 cap) with payment tracking
- **Reports**: Overdue loans, most borrowed books, fine statistics

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL 12+

### Option 1: Automated Setup (Recommended)

```powershell
# 1. Open PowerShell and navigate to this folder
cd LBMS

# 2. Run the setup script
.\setup.ps1

# 3. Start the application
.\venv\Scripts\Activate.ps1
python backend/app.py
```

The setup script will:
- Create a virtual environment
- Install dependencies
- Configure your database connection
- Set up the database schema and sample data

### Option 2: Manual Setup

```powershell
# 1. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env file from template
copy .env.example .env
# Edit .env with your PostgreSQL credentials

# 4. Set up PostgreSQL database
psql -U postgres
CREATE DATABASE library_db;
\q

# 5. Apply schema and sample data
psql -U postgres -d library_db -f database/schema.sql
psql -U postgres -d library_db -f database/seed_data.sql

# 6. Run the application
python backend/app.py
```

### Access the Application

Open your browser to: **http://localhost:5000**

## Project Structure

```
LBMS/
├── backend/
│   ├── app.py          # Flask application & routes
│   └── models.py       # SQLAlchemy ORM models
├── database/
│   ├── schema.sql      # PostgreSQL schema (10 tables)
│   └── seed_data.sql   # Sample data for testing
├── frontend/
│   └── templates/      # Jinja2 HTML templates
├── .env.example        # Environment template
├── requirements.txt    # Python dependencies
├── setup.ps1          # Automated setup script
└── README.md          # This file
```

## Database Schema

### Entities (10 tables)

| Table | Description |
|-------|-------------|
| `book` | Catalog of book titles |
| `author` | Book authors |
| `publisher` | Publishing companies |
| `book_authors` | Many-to-many junction table |
| `copy` | Physical copies of books |
| `branch` | Library branch locations |
| `staff` | Library employees |
| `member` | Library patrons |
| `loan` | Checkout transactions |
| `reservation` | Book holds queue |
| `fine` | Fines and penalties |

## Business Rules

| Rule | Details |
|------|---------|
| Loan Duration | 14 days (Student/Public), 30 days (Faculty) |
| Maximum Loans | 5 books per member |
| Renewals | Up to 2 per loan |
| Overdue Fines | $0.50/day, capped at $10/book |
| Borrowing Restriction | Members with fines ≥$10 cannot borrow |
| Reservation Expiry | 3 days after copy becomes available |

## Technology Stack

- **Backend**: Python Flask 3.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Frontend**: HTML5, Bootstrap 5, Jinja2 Templates
- **Styling**: Custom CSS with Nunito Sans font

## Sample Credentials

The sample data includes:
- **8 members** (students, faculty, public)
- **15 books** across multiple subjects
- **30+ copies** distributed across 3 branches
- **6 staff members** with different roles

## Troubleshooting

### Database Connection Error

1. Verify PostgreSQL is running
2. Check your `.env` file has correct credentials
3. Ensure the database exists: `psql -U postgres -l`

### Module Not Found

```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Port Already in Use

The app runs on port 5000 by default. To change it, edit `backend/app.py`:
```python
app.run(debug=True, port=5001)  # Change to different port
```

## License

Educational use - Database Management Course Project

