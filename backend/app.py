"""
Flask Application for Library Management System
Main routing and business logic
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
from datetime import datetime, timedelta
from sqlalchemy import or_, and_, func
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from models import (
    db, Book, Author, Publisher, Copy, Member, 
    Loan, Reservation, Fine, Branch, Staff, book_authors
)

# Initialize Flask app
app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(24).hex())
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 
    'postgresql+psycopg://postgres:password@localhost/library_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
CORS(app)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def calculate_due_date(membership_type):
    """Calculate due date based on membership type
    - Faculty: 30 days
    - Student/Public: 14 days
    """
    days = 30 if membership_type == 'Faculty' else 14
    return datetime.utcnow().date() + timedelta(days=days)


def calculate_overdue_fine(days_overdue):
    """Calculate fine amount: $0.50 per day, capped at $10"""
    return min(days_overdue * 0.50, 10.00)


# ============================================================================
# HOME & DASHBOARD ROUTES
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    """Staff dashboard with library statistics"""
    try:
        stats = {
            'total_books': db.session.query(Book).count(),
            'total_copies': db.session.query(Copy).count(),
            'available_copies': db.session.query(Copy).filter_by(status='Available').count(),
            'total_members': db.session.query(Member).filter_by(status='Active').count(),
            'active_loans': db.session.query(Loan).filter(Loan.return_date == None).count(),
            'overdue_loans': db.session.query(Loan).filter(
                and_(Loan.return_date == None, Loan.due_date < datetime.utcnow().date())
            ).count(),
            'pending_reservations': db.session.query(Reservation).filter_by(status='Pending').count(),
            'unpaid_fines': db.session.query(func.sum(Fine.amount)).filter_by(status='Unpaid').scalar() or 0
        }
        return render_template('dashboard.html', stats=stats)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('dashboard.html', stats={})


# ============================================================================
# CATALOG MANAGEMENT ROUTES
# ============================================================================

@app.route('/catalog')
def catalog():
    """Browse book catalog with search and filtering"""
    search_query = request.args.get('search', '')
    subject_filter = request.args.get('subject', '')
    
    try:
        query = db.session.query(Book)
        
        if search_query:
            query = query.filter(
                or_(
                    Book.title.ilike(f'%{search_query}%'),
                    Book.isbn.ilike(f'%{search_query}%')
                )
            )
        
        if subject_filter:
            query = query.filter_by(subject=subject_filter)
        
        books = query.all()
        
        # Get available subjects for filter dropdown
        subjects = db.session.query(Book.subject).distinct().all()
        subjects = [s[0] for s in subjects if s[0]]
        
        branches = db.session.query(Branch).all()
        
        return render_template('catalog.html', books=books, subjects=subjects, branches=branches)
    except Exception as e:
        flash(f'Error loading catalog: {str(e)}', 'error')
        return render_template('catalog.html', books=[], subjects=[], branches=[])


@app.route('/book/<int:book_id>')
def book_detail(book_id):
    """Book detail page with copy information"""
    try:
        book = db.session.query(Book).get_or_404(book_id)
        copies = db.session.query(Copy).filter_by(book_id=book_id).all()
        members = db.session.query(Member).filter_by(status='Active').all()
        return render_template('book_detail.html', book=book, copies=copies, members=members)
    except Exception as e:
        flash(f'Error loading book details: {str(e)}', 'error')
        return redirect(url_for('catalog'))


@app.route('/book/add', methods=['GET', 'POST'])
def add_book():
    """Add new book to catalog"""
    if request.method == 'POST':
        try:
            data = request.form
            
            book = Book(
                isbn=data.get('isbn'),
                title=data['title'],
                edition=data.get('edition'),
                publication_year=int(data.get('publication_year', 0)) or None,
                subject=data.get('subject'),
                description=data.get('description'),
                publisher_id=int(data.get('publisher_id')) if data.get('publisher_id') else None
            )
            
            db.session.add(book)
            db.session.flush()
            
            # Add authors
            author_ids = request.form.getlist('author_ids')
            for author_id in author_ids:
                if author_id:
                    author = db.session.query(Author).get(int(author_id))
                    if author:
                        book.authors.append(author)
            
            db.session.commit()
            flash(f'Book "{book.title}" added successfully!', 'success')
            return redirect(url_for('book_detail', book_id=book.book_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding book: {str(e)}', 'error')
    
    publishers = db.session.query(Publisher).all()
    authors = db.session.query(Author).all()
    return render_template('add_book.html', publishers=publishers, authors=authors)


@app.route('/book/<int:book_id>/edit', methods=['GET', 'POST'])
def edit_book(book_id):
    """Edit book details"""
    book = db.session.query(Book).get_or_404(book_id)
    
    if request.method == 'POST':
        try:
            data = request.form
            
            book.isbn = data.get('isbn')
            book.title = data['title']
            book.edition = data.get('edition')
            book.publication_year = int(data.get('publication_year', 0)) or None
            book.subject = data.get('subject')
            book.description = data.get('description')
            book.publisher_id = int(data.get('publisher_id')) if data.get('publisher_id') else None
            
            # Update authors
            book.authors.clear()
            author_ids = request.form.getlist('author_ids')
            for author_id in author_ids:
                if author_id:
                    author = db.session.query(Author).get(int(author_id))
                    if author:
                        book.authors.append(author)
            
            db.session.commit()
            flash(f'Book "{book.title}" updated successfully!', 'success')
            return redirect(url_for('book_detail', book_id=book.book_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating book: {str(e)}', 'error')
    
    publishers = db.session.query(Publisher).all()
    authors = db.session.query(Author).all()
    return render_template('edit_book.html', book=book, publishers=publishers, authors=authors)


@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """Delete book from catalog"""
    try:
        book = db.session.query(Book).get_or_404(book_id)
        title = book.title
        db.session.delete(book)
        db.session.commit()
        flash(f'Book "{title}" deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting book: {str(e)}', 'error')
    return redirect(url_for('catalog'))


@app.route('/copy/add/<int:book_id>', methods=['GET', 'POST'])
def add_copy(book_id):
    """Add physical copy of a book"""
    book = db.session.query(Book).get_or_404(book_id)
    
    if request.method == 'POST':
        try:
            data = request.form
            
            copy = Copy(
                book_id=book_id,
                branch_id=int(data['branch_id']),
                barcode=data['barcode'],
                status=data.get('status', 'Available'),
                condition=data.get('condition', 'Good')
            )
            
            db.session.add(copy)
            db.session.commit()
            flash('Copy added successfully!', 'success')
            return redirect(url_for('book_detail', book_id=book_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding copy: {str(e)}', 'error')
    
    branches = db.session.query(Branch).all()
    return render_template('add_copy.html', book=book, branches=branches)


# ============================================================================
# MEMBER MANAGEMENT ROUTES
# ============================================================================

@app.route('/members')
def members():
    """List all members with search"""
    search = request.args.get('search', '')
    
    try:
        query = db.session.query(Member)
        
        if search:
            query = query.filter(
                or_(
                    Member.first_name.ilike(f'%{search}%'),
                    Member.last_name.ilike(f'%{search}%'),
                    Member.email.ilike(f'%{search}%')
                )
            )
        
        members_list = query.all()
        return render_template('members.html', members=members_list)
    except Exception as e:
        flash(f'Error loading members: {str(e)}', 'error')
        return render_template('members.html', members=[])


@app.route('/member/<int:member_id>')
def member_detail(member_id):
    """Member detail page with loans and history"""
    try:
        member = db.session.query(Member).get_or_404(member_id)
        active_loans = db.session.query(Loan).filter_by(member_id=member_id, return_date=None).all()
        loan_history = db.session.query(Loan).filter(
            and_(Loan.member_id == member_id, Loan.return_date != None)
        ).order_by(Loan.return_date.desc()).limit(10).all()
        unpaid_fines = db.session.query(Fine).filter_by(member_id=member_id, status='Unpaid').all()
        
        return render_template('member_detail.html', 
                             member=member, 
                             active_loans=active_loans, 
                             loan_history=loan_history,
                             unpaid_fines=unpaid_fines)
    except Exception as e:
        flash(f'Error loading member details: {str(e)}', 'error')
        return redirect(url_for('members'))


@app.route('/member/add', methods=['GET', 'POST'])
def add_member():
    """Register new member"""
    if request.method == 'POST':
        try:
            data = request.form
            
            membership_type = data['membership_type']
            expiration_days = 730 if membership_type == 'Faculty' else 365
            
            member = Member(
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                phone=data.get('phone'),
                address=data.get('address'),
                membership_type=membership_type,
                expiration_date=datetime.utcnow().date() + timedelta(days=expiration_days)
            )
            
            db.session.add(member)
            db.session.commit()
            flash(f'Member {member.full_name} registered successfully!', 'success')
            return redirect(url_for('member_detail', member_id=member.member_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering member: {str(e)}', 'error')
    
    return render_template('add_member.html')


@app.route('/member/<int:member_id>/edit', methods=['GET', 'POST'])
def edit_member(member_id):
    """Edit member details"""
    member = db.session.query(Member).get_or_404(member_id)
    
    if request.method == 'POST':
        try:
            data = request.form
            
            member.first_name = data['first_name']
            member.last_name = data['last_name']
            member.email = data['email']
            member.phone = data.get('phone')
            member.address = data.get('address')
            member.status = data.get('status', member.status)
            
            db.session.commit()
            flash(f'Member {member.full_name} updated successfully!', 'success')
            return redirect(url_for('member_detail', member_id=member_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating member: {str(e)}', 'error')
    
    return render_template('edit_member.html', member=member)


# ============================================================================
# CIRCULATION ROUTES
# ============================================================================

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Checkout book to member"""
    if request.method == 'POST':
        try:
            data = request.form
            
            member = db.session.query(Member).get(int(data['member_id']))
            copy = db.session.query(Copy).get(int(data['copy_id']))
            staff_id = int(data['staff_id']) if data.get('staff_id') else None
            
            # Validation
            if not member.can_borrow:
                flash('Member cannot borrow due to outstanding fines or inactive status!', 'error')
                return redirect(url_for('checkout'))
            
            if member.active_loans_count >= 5:
                flash('Member has reached maximum loan limit (5 books)!', 'error')
                return redirect(url_for('checkout'))
            
            if copy.status != 'Available':
                flash('Copy is not available for checkout!', 'error')
                return redirect(url_for('checkout'))
            
            # Create loan
            due_date = calculate_due_date(member.membership_type)
            
            loan = Loan(
                copy_id=copy.copy_id,
                member_id=member.member_id,
                staff_id=staff_id,
                due_date=due_date
            )
            
            copy.status = 'On Loan'
            
            db.session.add(loan)
            db.session.commit()
            
            flash(f'Book checked out successfully! Due date: {due_date}', 'success')
            return redirect(url_for('member_detail', member_id=member.member_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error during checkout: {str(e)}', 'error')
    
    members = db.session.query(Member).filter_by(status='Active').all()
    available_copies = db.session.query(Copy).filter_by(status='Available').all()
    staff_list = db.session.query(Staff).all()
    
    return render_template('checkout.html', members=members, copies=available_copies, staff=staff_list)


@app.route('/return/<int:loan_id>', methods=['POST'])
def return_book(loan_id):
    """Return book and calculate fines if overdue"""
    try:
        loan = db.session.query(Loan).get_or_404(loan_id)
        
        if loan.return_date:
            flash('Book already returned!', 'warning')
            return redirect(url_for('member_detail', member_id=loan.member_id))
        
        loan.return_date = datetime.utcnow()
        loan.copy.status = 'Available'
        
        # Check if overdue and create fine
        if loan.is_overdue:
            fine_amount = calculate_overdue_fine(loan.days_overdue)
            
            fine = Fine(
                loan_id=loan.loan_id,
                member_id=loan.member_id,
                fine_type='Overdue',
                amount=fine_amount
            )
            
            loan.member.fine_balance = float(loan.member.fine_balance) + fine_amount
            
            db.session.add(fine)
            flash(f'Book returned. Overdue fine assessed: ${fine_amount:.2f}', 'warning')
        else:
            flash('Book returned successfully!', 'success')
        
        db.session.commit()
        
        # Check for pending reservations
        pending_reservation = db.session.query(Reservation).filter_by(
            book_id=loan.copy.book_id,
            status='Pending'
        ).order_by(Reservation.reservation_date).first()
        
        if pending_reservation:
            pending_reservation.status = 'Ready'
            pending_reservation.assigned_copy_id = loan.copy_id
            pending_reservation.ready_date = datetime.utcnow()
            pending_reservation.expiration_date = datetime.utcnow().date() + timedelta(days=3)
            loan.copy.status = 'Reserved'
            db.session.commit()
            flash(f'Copy reserved for {pending_reservation.member.full_name}', 'info')
        
        return redirect(url_for('member_detail', member_id=loan.member_id))
    except Exception as e:
        db.session.rollback()
        flash(f'Error returning book: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


@app.route('/renew/<int:loan_id>', methods=['POST'])
def renew_loan(loan_id):
    """Renew loan if eligible"""
    try:
        loan = db.session.query(Loan).get_or_404(loan_id)
        
        if loan.return_date:
            flash('Cannot renew returned book!', 'error')
            return redirect(url_for('member_detail', member_id=loan.member_id))
        
        if loan.is_overdue:
            flash('Cannot renew overdue book!', 'error')
            return redirect(url_for('member_detail', member_id=loan.member_id))
        
        if loan.renewal_count >= 2:
            flash('Maximum renewals reached (2)!', 'error')
            return redirect(url_for('member_detail', member_id=loan.member_id))
        
        # Renew
        loan.renewal_count += 1
        days = 30 if loan.member.membership_type == 'Faculty' else 14
        loan.due_date = loan.due_date + timedelta(days=days)
        
        db.session.commit()
        flash(f'Loan renewed! New due date: {loan.due_date}', 'success')
        return redirect(url_for('member_detail', member_id=loan.member_id))
    except Exception as e:
        db.session.rollback()
        flash(f'Error renewing loan: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


# ============================================================================
# RESERVATION ROUTES
# ============================================================================

@app.route('/reserve/<int:book_id>', methods=['POST'])
def reserve_book(book_id):
    """Place reservation on a book"""
    try:
        member_id = int(request.form['member_id'])
        
        member = db.session.query(Member).get(member_id)
        book = db.session.query(Book).get(book_id)
        
        if not member.can_borrow:
            flash('Cannot place reservation due to outstanding fines or inactive status!', 'error')
            return redirect(url_for('book_detail', book_id=book_id))
        
        # Check if member already has reservation for this book
        existing = db.session.query(Reservation).filter_by(
            member_id=member_id,
            book_id=book_id,
            status='Pending'
        ).first()
        
        if existing:
            flash('You already have a reservation for this book!', 'warning')
            return redirect(url_for('book_detail', book_id=book_id))
        
        reservation = Reservation(
            book_id=book_id,
            member_id=member_id
        )
        
        db.session.add(reservation)
        db.session.commit()
        
        flash('Reservation placed successfully!', 'success')
        return redirect(url_for('member_detail', member_id=member_id))
    except Exception as e:
        db.session.rollback()
        flash(f'Error placing reservation: {str(e)}', 'error')
        return redirect(url_for('book_detail', book_id=book_id))


# ============================================================================
# FINE MANAGEMENT ROUTES
# ============================================================================

@app.route('/fine/<int:fine_id>/pay', methods=['POST'])
def pay_fine(fine_id):
    """Process fine payment"""
    try:
        fine = db.session.query(Fine).get_or_404(fine_id)
        
        if fine.status == 'Paid':
            flash('Fine already paid!', 'warning')
            return redirect(url_for('member_detail', member_id=fine.member_id))
        
        fine.status = 'Paid'
        fine.paid_date = datetime.utcnow().date()
        
        fine.member.fine_balance = float(fine.member.fine_balance) - float(fine.amount)
        
        db.session.commit()
        flash(f'Fine of ${fine.amount} paid successfully!', 'success')
        return redirect(url_for('member_detail', member_id=fine.member_id))
    except Exception as e:
        db.session.rollback()
        flash(f'Error processing payment: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


# ============================================================================
# REPORTS ROUTES
# ============================================================================

@app.route('/reports')
def reports():
    """Reports and analytics page"""
    try:
        # Overdue loans
        overdue_loans = db.session.query(Loan).filter(
            and_(Loan.return_date == None, Loan.due_date < datetime.utcnow().date())
        ).all()
        
        # Most borrowed books (JOIN query demonstration)
        most_borrowed = db.session.query(
            Book.title,
            func.count(Loan.loan_id).label('loan_count')
        ).select_from(Book).join(Copy).join(Loan).group_by(Book.book_id, Book.title).order_by(
            func.count(Loan.loan_id).desc()
        ).limit(10).all()
        
        # Fine statistics (AGGREGATE query demonstration)
        fine_stats = db.session.query(
            func.count(Fine.fine_id).label('total_fines'),
            func.sum(Fine.amount).label('total_amount'),
            func.sum(func.case([(Fine.status == 'Unpaid', Fine.amount)], else_=0)).label('unpaid_amount')
        ).first()
        
        return render_template('reports.html', 
                             overdue_loans=overdue_loans,
                             most_borrowed=most_borrowed,
                             fine_stats=fine_stats)
    except Exception as e:
        flash(f'Error loading reports: {str(e)}', 'error')
        return render_template('reports.html', overdue_loans=[], most_borrowed=[], fine_stats=None)


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/search')
def api_search():
    """Search API endpoint for autocomplete"""
    query = request.args.get('q', '')
    
    try:
        books = db.session.query(Book).filter(
            or_(
                Book.title.ilike(f'%{query}%'),
                Book.isbn.ilike(f'%{query}%')
            )
        ).limit(10).all()
        
        return jsonify([book.to_dict() for book in books])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/members')
def api_members():
    """Members API endpoint"""
    try:
        members = db.session.query(Member).filter_by(status='Active').all()
        return jsonify([m.to_dict() for m in members])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)

