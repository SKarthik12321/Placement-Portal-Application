import re
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Student, Company

auth_bp = Blueprint('auth', __name__)


# ─── Login ───────────────────────────────────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return _redirect_dashboard(current_user.role)

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = User.query.filter_by(username=username).first()

        if not user or not user.check_password(password):
            flash('Invalid username or password.', 'danger')
            return render_template('auth/login.html')

        if user.is_blacklisted:
            flash('Your account has been blacklisted. Contact the admin.', 'danger')
            return render_template('auth/login.html')

        # Companies must be approved before login
        if user.role == 'company':
            company = Company.query.filter_by(user_id=user.id).first()
            if company and company.approval_status == 'pending':
                flash('Your company registration is awaiting admin approval.', 'warning')
                return render_template('auth/login.html')
            if company and company.approval_status == 'rejected':
                flash('Your company registration was rejected by the admin.', 'danger')
                return render_template('auth/login.html')

        login_user(user)
        flash(f'Welcome back, {user.username}!', 'success')
        next_page = request.args.get('next')
        return redirect(next_page or _redirect_dashboard(user.role))

    return render_template('auth/login.html')


# ─── Register Student ─────────────────────────────────────────────────────────

@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if current_user.is_authenticated:
        return _redirect_dashboard(current_user.role)

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        name = request.form.get('name', '').strip()
        roll_no = request.form.get('roll_no', '').strip()
        branch = request.form.get('branch', '').strip()
        cgpa = request.form.get('cgpa', '0').strip()
        phone = request.form.get('phone', '').strip()

        # Validation
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register_student.html')

        # Password strength: 1 uppercase, 1 digit, 1 special char, min 5 chars
        pw_pattern = re.compile(
            r'^(?=(?:.*[A-Z]){1})(?=(?:.*[0-9]){1})(?=(?:.*[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]){1}).{5,}$'
        )
        if not pw_pattern.match(password):
            flash('Password must be at least 5 characters with 1 uppercase letter, 1 number, and 1 special character.', 'danger')
            return render_template('auth/register_student.html')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('auth/register_student.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register_student.html')
        if Student.query.filter_by(roll_no=roll_no).first():
            flash('Roll number already registered.', 'danger')
            return render_template('auth/register_student.html')

        # Phone validation: exactly 10 digits, starts with 6-9 (Indian mobile)
        if phone:
            if not re.fullmatch(r'[6-9][0-9]{9}', phone):
                flash('Phone number must be exactly 10 digits and start with 6, 7, 8 or 9 (no country code).', 'danger')
                return render_template('auth/register_student.html')

        try:
            cgpa_val = float(cgpa)
            if not (0.0 <= cgpa_val <= 10.0):
                raise ValueError
        except ValueError:
            flash('CGPA must be a number between 0 and 10.', 'danger')
            return render_template('auth/register_student.html')

        user = User(username=username, email=email, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # get user.id

        student = Student(
            user_id=user.id,
            name=name,
            roll_no=roll_no,
            branch=branch,
            cgpa=cgpa_val,
            phone=phone
        )
        db.session.add(student)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_student.html')


# ─── Register Company ─────────────────────────────────────────────────────────

@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if current_user.is_authenticated:
        return _redirect_dashboard(current_user.role)

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        company_name = request.form.get('company_name', '').strip()
        hr_name = request.form.get('hr_name', '').strip()
        hr_contact = request.form.get('hr_contact', '').strip()
        website = request.form.get('website', '').strip()
        industry = request.form.get('industry', '').strip()
        description = request.form.get('description', '').strip()

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register_company.html')

        # Password strength
        pw_pattern = re.compile(
            r'^(?=(?:.*[A-Z]){1})(?=(?:.*[0-9]){1})(?=(?:.*[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]){1}).{5,}$'
        )
        if not pw_pattern.match(password):
            flash('Password must be at least 5 characters with 1 uppercase letter, 1 number, and 1 special character.', 'danger')
            return render_template('auth/register_company.html')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('auth/register_company.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register_company.html')

        # HR phone validation
        if hr_contact:
            if not re.fullmatch(r'[6-9][0-9]{9}', hr_contact):
                flash('HR phone must be exactly 10 digits starting with 6, 7, 8 or 9 (no country code).', 'danger')
                return render_template('auth/register_company.html')

        user = User(username=username, email=email, role='company')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        company = Company(
            user_id=user.id,
            company_name=company_name,
            hr_name=hr_name,
            hr_contact=hr_contact,
            website=website,
            industry=industry,
            description=description
        )
        db.session.add(company)
        db.session.commit()

        flash('Company registered! Await admin approval before logging in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_company.html')


# ─── Logout ───────────────────────────────────────────────────────────────────

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


# ─── Helper ───────────────────────────────────────────────────────────────────

def _redirect_dashboard(role):
    if role == 'admin':
        return url_for('admin.dashboard')
    elif role == 'company':
        return url_for('company.dashboard')
    else:
        return url_for('student.dashboard')
