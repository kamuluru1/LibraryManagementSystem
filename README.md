# 📚 Library Management System

A full-stack web application for managing library operations including catalog management, member services, book circulation, and automated fine calculation.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-4169E1?style=flat&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat&logo=bootstrap&logoColor=white)

---

## 🎯 Project Overview

This Library Management System demonstrates proficiency in **full-stack development**, **relational database design**, and **business logic implementation**. Built as a comprehensive solution for library operations, it handles the complete lifecycle of book lending—from catalog organization to automated fine calculation.

### Key Highlights

- **Normalized Database Schema** — 10 interconnected tables with proper foreign key relationships and constraints
- **Complex SQL Operations** — JOINs, aggregations, subqueries, and transaction management
- **RESTful Architecture** — Clean separation between routes, models, and templates
- **Business Rule Engine** — Automated due dates, fine calculation, and borrowing restrictions

---

## ✨ Features

| Module | Capabilities |
|--------|-------------|
| **📖 Catalog** | CRUD operations for books, authors, publishers; multi-branch inventory tracking |
| **👥 Members** | Registration, profile management, borrowing history, account status |
| **🔄 Circulation** | Checkout/return workflow, renewal system (max 2), copy availability tracking |
| **📋 Reservations** | FIFO queue system, automatic copy assignment when returned |
| **💰 Fines** | Auto-calculated overdue fines ($0.50/day, $10 cap), payment processing |
| **📊 Reports** | Overdue loans dashboard, most borrowed titles, fine analytics |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend Layer                          │
│            HTML5 + Bootstrap 5 + Jinja2 Templates           │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    Application Layer                         │
│                    Flask 3.0 + Python                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Routes    │  │  Business   │  │   API Endpoints     │  │
│  │  (app.py)   │  │    Logic    │  │   (JSON responses)  │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                      ORM Layer                               │
│              SQLAlchemy 2.0 + psycopg3                       │
│         (models.py - 10 entity classes)                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    Database Layer                            │
│                     PostgreSQL                               │
│    10 Tables │ Foreign Keys │ Indexes │ Constraints          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🗄️ Database Design

### Entity-Relationship Model

The database implements a **normalized schema** with proper relationships:

```
                    ┌───────────┐
                    │ publisher │
                    └─────┬─────┘
                          │ 1:N
    ┌──────────┐    ┌─────▼─────┐    ┌────────────────┐
    │  author  │◄──►│   book    │───►│     copy       │
    └──────────┘ M:N└───────────┘ 1:N└───────┬────────┘
                          │                  │
                          │              ┌───▼───┐
                    ┌─────▼─────┐        │ loan  │◄─────┐
                    │reservation│        └───┬───┘      │
                    └───────────┘            │      ┌───▼───┐
                          │              ┌───▼───┐  │ fine  │
                    ┌─────▼─────┐        │member │  └───────┘
                    │  branch   │        └───────┘
                    └───────────┘             ▲
                          │                  │
                    ┌─────▼─────┐            │
                    │   staff   │────────────┘
                    └───────────┘      processes
```

### Tables Overview

| Entity | Key Attributes | Relationships |
|--------|---------------|---------------|
| `book` | ISBN, title, edition, subject | Has many copies, many authors |
| `copy` | Barcode, status, condition | Belongs to book and branch |
| `member` | Name, email, membership type, fine balance | Has many loans |
| `loan` | Checkout date, due date, return date, renewals | Links copy to member |
| `reservation` | Status, queue position, expiration | Links book to member |
| `fine` | Amount, type, status | Links loan to member |

---

## 💼 Business Logic Implemented

```python
# Loan duration based on membership type
def calculate_due_date(membership_type):
    days = 30 if membership_type == 'Faculty' else 14
    return datetime.now().date() + timedelta(days=days)

# Automatic overdue fine calculation
def calculate_overdue_fine(days_overdue):
    return min(days_overdue * 0.50, 10.00)  # $0.50/day, $10 cap
```

### Enforcement Rules

- ✅ Maximum 5 concurrent loans per member
- ✅ Maximum 2 renewals per loan
- ✅ Borrowing blocked when fines ≥ $10
- ✅ 3-day hold expiration for reserved copies
- ✅ Automatic status updates (Available → On Loan → Reserved)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Python 3.9+, Flask 3.0, SQLAlchemy 2.0 |
| **Database** | PostgreSQL 15+, psycopg3 |
| **Frontend** | HTML5, Bootstrap 5.3, Jinja2 |
| **Tools** | python-dotenv, Flask-CORS |

---

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/LBMS.git
cd LBMS

# Run automated setup (Windows PowerShell)
.\setup.ps1

# Start the server
.\venv\Scripts\Activate.ps1
python backend/app.py
```

Then open **http://localhost:5000** in your browser.

> 📖 See [SETUP.md](SETUP.md) for detailed installation instructions and troubleshooting.

---

## 📁 Project Structure

```
LBMS/
├── backend/
│   ├── app.py              # Flask routes & business logic (650+ lines)
│   └── models.py           # SQLAlchemy ORM models (10 entities)
├── database/
│   ├── schema.sql          # PostgreSQL DDL with constraints
│   └── seed_data.sql       # Sample data (15 books, 8 members, 30+ copies)
├── frontend/
│   └── templates/          # 14 Jinja2 templates
│       ├── base.html       # Layout with navigation
│       ├── dashboard.html  # Staff dashboard with stats
│       ├── catalog.html    # Book search & filtering
│       └── ...
├── requirements.txt        # Python dependencies
├── setup.ps1              # Automated setup script
└── README.md
```

---

## 📈 Skills Demonstrated

- **Database Design**: Normalization, ER modeling, constraint definition
- **SQL**: Complex queries with JOINs, aggregations, subqueries
- **Python**: OOP, Flask framework, SQLAlchemy ORM
- **Web Development**: RESTful design, template rendering, form handling
- **Software Engineering**: Environment configuration, error handling, code organization

---

## 📄 License

This project was developed for educational purposes as part of a Database Management course.

---

<p align="center">
  <i>Built with ☕ and Python</i>
</p>
