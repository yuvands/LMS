from flask import render_template, request, redirect, url_for, flash, session, current_app
from app import mysql  # Import the mysql instance from __init__.py
import bcrypt
from functools import wraps
import datetime

# --- Helper Functions ---

def get_db():
    """Returns a new database cursor."""
    return mysql.connection.cursor()

def commit_db():
    """Commits the database transaction."""
    mysql.connection.commit()

def get_app():
    """Helper to get the current Flask app."""
    return current_app._get_current_object()


# --- Decorators ---

def login_required(role="any"):
    """
    Decorator to ensure a user is logged in.
    Can also check for a specific role ('admin' or 'customer').
    """
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if 'logged_in' not in session:
                flash('Please log in to access this page.', 'danger')
                return redirect(url_for('login'))
            
            if role != "any" and session.get('role') != role:
                flash(f'You must be an {role} to access this page.', 'danger')
                return redirect(url_of('index'))
                
            return fn(*args, **kwargs)
        return decorated_view
    return wrapper


# --- Main Routes ---

@get_app().route('/')
def index():
    """Home page."""
    return render_template('index.html')

@get_app().route('/register', methods=['GET', 'POST'])
def register():
    """User registration page."""
    if request.method == 'POST':
        # Get form data
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        
        # Hash the password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        try:
            cur = get_db()
            
            # 1. Insert into users table
            cur.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                (username, hashed_password, 'customer')
            )
            
            # Get the new user_id
            user_id = cur.lastrowid
            
            # 2. Insert into customers table
            cur.execute(
                "INSERT INTO customers (user_id, full_name, email, phone, address) VALUES (%s, %s, %s, %s, %s)",
                (user_id, full_name, email, phone, address)
            )
            
            commit_db()
            cur.close()
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            flash(f'An error occurred: {e}. Username or email may already exist.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')


@get_app().route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    if request.method == 'POST':
        username = request.form['username']
        password_candidate = request.form['password'].encode('utf-8')
        
        cur = get_db()
        cur.execute("SELECT * FROM users WHERE username = %s", [username])
        user = cur.fetchone()
        cur.close()
        
        if user and bcrypt.checkpw(password_candidate, user['password_hash'].encode('utf-8')):
            # Password matches
            session['logged_in'] = True
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            flash('You are now logged in.', 'success')
            return redirect(url_for('dashboard'))
        else:
            # Invalid credentials
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))
            
    return render_template('login.html')

@get_app().route('/logout')
@login_required()
def logout():
    """Logs the user out."""
    session.clear()
    flash('You are now logged out.', 'success')
    return redirect(url_for('login'))


# --- Dashboard Routes ---

@get_app().route('/dashboard')
@login_required()
def dashboard():
    """Redirects user to the correct dashboard based on role."""
    if session['role'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif session['role'] == 'customer':
        return redirect(url_for('customer_dashboard'))
    else:
        return redirect(url_for('index'))

@get_app().route('/dashboard/admin')
@login_required(role="admin")
def admin_dashboard():
    """Admin dashboard to view all applications."""
    cur = get_db()
    # Fetch all applications with customer details
    cur.execute("""
        SELECT la.*, c.full_name, lp.product_name
        FROM loanapplications la
        JOIN customers c ON la.customer_id = c.customer_id
        JOIN loanproducts lp ON la.product_id = lp.product_id
    """)
    applications = cur.fetchall()
    cur.close()
    
    return render_template('dashboard_admin.html', applications=applications)

@get_app().route('/dashboard/customer')
@login_required(role="customer")
def customer_dashboard():
    """Customer dashboard to view their own applications and loans."""
    cur = get_db()
    
    # Get customer_id from user_id in session
    cur.execute("SELECT customer_id FROM customers WHERE user_id = %s", [session['user_id']])
    customer = cur.fetchone()
    
    if not customer:
        flash('Customer profile not found.', 'danger')
        return redirect(url_for('logout'))
        
    customer_id = customer['customer_id']
    
    # Fetch this customer's applications
    cur.execute("""
        SELECT la.*, lp.product_name
        FROM loanapplications la
        JOIN loanproducts lp ON la.product_id = lp.product_id
        WHERE la.customer_id = %s
    """, [customer_id])
    applications = cur.fetchall()
    
    # Fetch this customer's active loans
    cur.execute("""
        SELECT l.*, la.requested_amount, lp.product_name
        FROM loans l
        JOIN loanapplications la ON l.application_id = la.application_id
        JOIN loanproducts lp ON la.product_id = lp.product_id
        WHERE la.customer_id = %s
    """, [customer_id])
    loans = cur.fetchall()
    
    cur.close()
    
    return render_template('dashboard_customer.html', applications=applications, loans=loans)


# --- Loan Application Routes ---

@get_app().route('/apply', methods=['GET', 'POST'])
@login_required(role="customer")
def apply_loan():
    """Page for a customer to apply for a new loan."""
    cur = get_db()
    
    if request.method == 'POST':
        # Get customer_id from session user_id
        cur.execute("SELECT customer_id FROM customers WHERE user_id = %s", [session['user_id']])
        customer = cur.fetchone()
        if not customer:
            flash('Error finding customer profile.', 'danger')
            return redirect(url_for('dashboard'))
        
        customer_id = customer['customer_id']
        product_id = request.form['product_id']
        amount = request.form['amount']
        term = request.form['term']
        application_date = datetime.date.today()
        
        # Insert into LoanApplications
        cur.execute(
            """
            INSERT INTO loanapplications 
            (customer_id, product_id, requested_amount, requested_term, status, application_date)
            VALUES (%s, %s, %s, %s, 'pending', %s)
            """,
            (customer_id, product_id, amount, term, application_date)
        )
        commit_db()
        cur.close()
        
        flash('Loan application submitted successfully!', 'success')
        return redirect(url_for('customer_dashboard'))

    # GET request: Show the form
    # Fetch loan products to populate the dropdown
    cur.execute("SELECT * FROM loanproducts")
    products = cur.fetchall()
    cur.close()
    
    return render_template('apply_loan.html', products=products)

