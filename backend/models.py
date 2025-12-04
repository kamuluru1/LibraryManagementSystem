"""
Database models for Library Management System
Using SQLAlchemy ORM with PostgreSQL
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from sqlalchemy.orm import relationship

db = SQLAlchemy()

# Junction table for many-to-many relationship between books and authors
book_authors = db.Table('book_authors',
    db.Column('book_id', db.Integer, db.ForeignKey('book.book_id'), primary_key=True),
    db.Column('author_id', db.Integer, db.ForeignKey('author.author_id'), primary_key=True)
)


class Branch(db.Model):
    """Library branch locations"""
    __tablename__ = 'branch'
    
    branch_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(15))
    opening_hours = db.Column(db.String(100))
    manager_id = db.Column(db.Integer, db.ForeignKey('staff.staff_id'))
    
    # Relationships
    copies = relationship('Copy', back_populates='branch')
    staff = relationship('Staff', back_populates='branch', foreign_keys='Staff.branch_id')
    
    def to_dict(self):
        return {
            'branch_id': self.branch_id,
            'name': self.name,
            'address': self.address,
            'phone': self.phone,
            'opening_hours': self.opening_hours
        }


class Staff(db.Model):
    """Library staff members"""
    __tablename__ = 'staff'
    
    staff_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False)
    branch_id = db.Column(db.Integer, db.ForeignKey('branch.branch_id'))
    hire_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    
    # Relationships
    branch = relationship('Branch', back_populates='staff', foreign_keys=[branch_id])
    loans = relationship('Loan', back_populates='staff')
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self):
        return {
            'staff_id': self.staff_id,
            'full_name': self.full_name,
            'email': self.email,
            'role': self.role,
            'branch_id': self.branch_id
        }


class Member(db.Model):
    """Library members/patrons"""
    __tablename__ = 'member'
    
    member_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    address = db.Column(db.Text)
    membership_type = db.Column(db.String(20), nullable=False)
    registration_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    expiration_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Active')
    fine_balance = db.Column(db.Numeric(10, 2), default=0.00)
    
    # Relationships
    loans = relationship('Loan', back_populates='member')
    reservations = relationship('Reservation', back_populates='member')
    fines = relationship('Fine', back_populates='member')
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def can_borrow(self):
        """Check if member can borrow (no excessive fines, active status)"""
        return self.status == 'Active' and float(self.fine_balance) < 10.00
    
    @property
    def active_loans_count(self):
        return len([loan for loan in self.loans if loan.return_date is None])
    
    def to_dict(self):
        return {
            'member_id': self.member_id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'membership_type': self.membership_type,
            'status': self.status,
            'fine_balance': float(self.fine_balance),
            'can_borrow': self.can_borrow
        }


class Publisher(db.Model):
    """Publishing companies"""
    __tablename__ = 'publisher'
    
    publisher_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100))
    country = db.Column(db.String(50))
    
    # Relationships
    books = relationship('Book', back_populates='publisher')
    
    def to_dict(self):
        return {
            'publisher_id': self.publisher_id,
            'name': self.name,
            'city': self.city,
            'country': self.country
        }


class Author(db.Model):
    """Book authors"""
    __tablename__ = 'author'
    
    author_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    birth_year = db.Column(db.Integer)
    nationality = db.Column(db.String(50))
    
    # Relationships
    books = relationship('Book', secondary=book_authors, back_populates='authors')
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self):
        return {
            'author_id': self.author_id,
            'full_name': self.full_name,
            'birth_year': self.birth_year,
            'nationality': self.nationality
        }


class Book(db.Model):
    """Catalog of book titles"""
    __tablename__ = 'book'
    
    book_id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(13), unique=True)
    title = db.Column(db.String(255), nullable=False)
    edition = db.Column(db.String(50))
    publication_year = db.Column(db.Integer)
    subject = db.Column(db.String(100))
    description = db.Column(db.Text)
    publisher_id = db.Column(db.Integer, db.ForeignKey('publisher.publisher_id'))
    
    # Relationships
    publisher = relationship('Publisher', back_populates='books')
    authors = relationship('Author', secondary=book_authors, back_populates='books')
    copies = relationship('Copy', back_populates='book', cascade='all, delete-orphan')
    reservations = relationship('Reservation', back_populates='book')
    
    @property
    def available_copies_count(self):
        return len([c for c in self.copies if c.status == 'Available'])
    
    @property
    def total_copies_count(self):
        return len(self.copies)
    
    def to_dict(self, include_authors=True):
        result = {
            'book_id': self.book_id,
            'isbn': self.isbn,
            'title': self.title,
            'edition': self.edition,
            'publication_year': self.publication_year,
            'subject': self.subject,
            'description': self.description,
            'available_copies': self.available_copies_count,
            'total_copies': self.total_copies_count
        }
        if include_authors and self.authors:
            result['authors'] = [a.full_name for a in self.authors]
        if self.publisher:
            result['publisher'] = self.publisher.name
        return result


class Copy(db.Model):
    """Physical copies of books"""
    __tablename__ = 'copy'
    
    copy_id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.book_id'), nullable=False)
    branch_id = db.Column(db.Integer, db.ForeignKey('branch.branch_id'), nullable=False)
    barcode = db.Column(db.String(50), unique=True, nullable=False)
    status = db.Column(db.String(20), default='Available')
    condition = db.Column(db.String(20), default='Good')
    acquisition_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    
    # Relationships
    book = relationship('Book', back_populates='copies')
    branch = relationship('Branch', back_populates='copies')
    loans = relationship('Loan', back_populates='copy')
    
    def to_dict(self):
        return {
            'copy_id': self.copy_id,
            'barcode': self.barcode,
            'status': self.status,
            'condition': self.condition,
            'branch': self.branch.name if self.branch else None,
            'book_title': self.book.title if self.book else None
        }


class Loan(db.Model):
    """Book checkout transactions"""
    __tablename__ = 'loan'
    
    loan_id = db.Column(db.Integer, primary_key=True)
    copy_id = db.Column(db.Integer, db.ForeignKey('copy.copy_id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('member.member_id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.staff_id'))
    checkout_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.DateTime)
    renewal_count = db.Column(db.Integer, default=0)
    
    # Relationships
    copy = relationship('Copy', back_populates='loans')
    member = relationship('Member', back_populates='loans')
    staff = relationship('Staff', back_populates='loans')
    fines = relationship('Fine', back_populates='loan')
    
    @property
    def is_overdue(self):
        if self.return_date:
            return False
        return datetime.utcnow().date() > self.due_date
    
    @property
    def days_overdue(self):
        if not self.is_overdue:
            return 0
        return (datetime.utcnow().date() - self.due_date).days
    
    def to_dict(self):
        return {
            'loan_id': self.loan_id,
            'member_name': self.member.full_name if self.member else None,
            'book_title': self.copy.book.title if self.copy else None,
            'checkout_date': self.checkout_date.isoformat() if self.checkout_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'return_date': self.return_date.isoformat() if self.return_date else None,
            'is_overdue': self.is_overdue,
            'days_overdue': self.days_overdue
        }


class Reservation(db.Model):
    """Book hold/reservation queue"""
    __tablename__ = 'reservation'
    
    reservation_id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.book_id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('member.member_id'), nullable=False)
    reservation_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Pending')
    ready_date = db.Column(db.DateTime)
    expiration_date = db.Column(db.Date)
    assigned_copy_id = db.Column(db.Integer, db.ForeignKey('copy.copy_id'))
    
    # Relationships
    book = relationship('Book', back_populates='reservations')
    member = relationship('Member', back_populates='reservations')
    assigned_copy = relationship('Copy')
    
    def to_dict(self):
        return {
            'reservation_id': self.reservation_id,
            'book_title': self.book.title if self.book else None,
            'member_name': self.member.full_name if self.member else None,
            'reservation_date': self.reservation_date.isoformat() if self.reservation_date else None,
            'status': self.status,
            'ready_date': self.ready_date.isoformat() if self.ready_date else None
        }


class Fine(db.Model):
    """Fines and penalties"""
    __tablename__ = 'fine'
    
    fine_id = db.Column(db.Integer, primary_key=True)
    loan_id = db.Column(db.Integer, db.ForeignKey('loan.loan_id'))
    member_id = db.Column(db.Integer, db.ForeignKey('member.member_id'), nullable=False)
    fine_type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    assessed_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    paid_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='Unpaid')
    
    # Relationships
    loan = relationship('Loan', back_populates='fines')
    member = relationship('Member', back_populates='fines')
    
    def to_dict(self):
        return {
            'fine_id': self.fine_id,
            'member_name': self.member.full_name if self.member else None,
            'fine_type': self.fine_type,
            'amount': float(self.amount),
            'assessed_date': self.assessed_date.isoformat() if self.assessed_date else None,
            'status': self.status
        }

