from functools import wraps
from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, Student, Company, PlacementDrive, Application

admin_bp = Blueprint('admin', __name__)


# ─── Access Control Decorator ────────────────────────────────────────────────

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─── Index redirect ───────────────────────────────────────────────────────────

@admin_bp.route('/')
@login_required
@admin_required
def index():
    return redirect(url_for('admin.dashboard'))


# ─── Dashboard ───────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()

    pending_companies = Company.query.filter_by(approval_status='pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='pending').count()

    # Chart data for application statuses
    app_applied = Application.query.filter_by(status='applied').count()
    app_shortlisted = Application.query.filter_by(status='shortlisted').count()
    app_selected = Application.query.filter_by(status='selected').count()
    app_rejected = Application.query.filter_by(status='rejected').count()

    # Chart data for drive statuses
    drives_pending = PlacementDrive.query.filter_by(status='pending').count()
    drives_approved = PlacementDrive.query.filter_by(status='approved').count()
    drives_closed = PlacementDrive.query.filter_by(status='closed').count()
    drives_rejected = PlacementDrive.query.filter_by(status='rejected').count()

    recent_apps = Application.query.order_by(Application.applied_at.desc()).limit(10).all()

    return render_template('admin/dashboard.html',
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        total_applications=total_applications,
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        app_applied=app_applied,
        app_shortlisted=app_shortlisted,
        app_selected=app_selected,
        app_rejected=app_rejected,
        drives_pending=drives_pending,
        drives_approved=drives_approved,
        drives_closed=drives_closed,
        drives_rejected=drives_rejected,
        recent_apps=recent_apps,
        now=datetime.utcnow(),
        today=date.today()
    )


# ─── Companies ───────────────────────────────────────────────────────────────

@admin_bp.route('/companies')
@login_required
@admin_required
def companies():
    status_filter = request.args.get('status', 'all')
    query = Company.query
    if status_filter != 'all':
        query = query.filter_by(approval_status=status_filter)
    all_companies = query.order_by(Company.created_at.desc()).all()
    return render_template('admin/companies.html', companies=all_companies, status_filter=status_filter)


@admin_bp.route('/companies/<int:company_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'approved'
    db.session.commit()
    flash(f'"{company.company_name}" has been approved.', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:company_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'rejected'
    db.session.commit()
    flash(f'"{company.company_name}" has been rejected.', 'warning')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:company_id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.user.is_blacklisted = not company.user.is_blacklisted
    action = 'blacklisted' if company.user.is_blacklisted else 'un-blacklisted'
    db.session.commit()
    flash(f'"{company.company_name}" has been {action}.', 'info')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:company_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_company(company_id):
    company = Company.query.get_or_404(company_id)
    name = company.company_name
    user = company.user
    db.session.delete(user)
    db.session.commit()
    flash(f'"{name}" has been deleted.', 'danger')
    return redirect(url_for('admin.companies'))


# ─── Students ────────────────────────────────────────────────────────────────

@admin_bp.route('/students')
@login_required
@admin_required
def students():
    all_students = Student.query.order_by(Student.created_at.desc()).all()
    return render_template('admin/students.html', students=all_students)


@admin_bp.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        student.name = request.form.get('name', student.name).strip()
        student.branch = request.form.get('branch', student.branch).strip()
        student.phone = request.form.get('phone', student.phone).strip()
        try:
            cgpa = float(request.form.get('cgpa', student.cgpa))
            if 0.0 <= cgpa <= 10.0:
                student.cgpa = cgpa
        except ValueError:
            flash('Invalid CGPA value.', 'danger')
            return render_template('admin/edit_student.html', student=student)
        db.session.commit()
        flash('Student updated.', 'success')
        return redirect(url_for('admin.students'))
    return render_template('admin/edit_student.html', student=student)


@admin_bp.route('/students/<int:student_id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.user.is_blacklisted = not student.user.is_blacklisted
    action = 'blacklisted' if student.user.is_blacklisted else 'un-blacklisted'
    db.session.commit()
    flash(f'"{student.name}" has been {action}.', 'info')
    return redirect(url_for('admin.students'))


@admin_bp.route('/students/<int:student_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    name = student.name
    user = student.user
    db.session.delete(user)
    db.session.commit()
    flash(f'"{name}" has been deleted.', 'danger')
    return redirect(url_for('admin.students'))


# ─── Drives ──────────────────────────────────────────────────────────────────

@admin_bp.route('/drives')
@login_required
@admin_required
def drives():
    status_filter = request.args.get('status', 'all')
    query = PlacementDrive.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    all_drives = query.order_by(PlacementDrive.created_at.desc()).all()
    return render_template('admin/drives.html', drives=all_drives, status_filter=status_filter, today=date.today())


@admin_bp.route('/drives/<int:drive_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'approved'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" approved.', 'success')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drives/<int:drive_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'rejected'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" rejected.', 'warning')
    return redirect(url_for('admin.drives'))


# ─── Applications ─────────────────────────────────────────────────────────────

@admin_bp.route('/applications')
@login_required
@admin_required
def applications():
    status_filter = request.args.get('status', 'all')
    query = Application.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    all_apps = query.order_by(Application.applied_at.desc()).all()
    return render_template('admin/applications.html', applications=all_apps, status_filter=status_filter)


# ─── Search ──────────────────────────────────────────────────────────────────

@admin_bp.route('/search')
@login_required
@admin_required
def search():
    query = request.args.get('q', '').strip()
    search_type = request.args.get('type', 'student')
    student_results = []
    company_results = []

    if query:
        if search_type in ('student', 'all'):
            student_results = Student.query.filter(
                (Student.name.ilike(f'%{query}%')) |
                (Student.roll_no.ilike(f'%{query}%')) |
                (Student.phone.ilike(f'%{query}%'))
            ).all()
        if search_type in ('company', 'all'):
            company_results = Company.query.filter(
                Company.company_name.ilike(f'%{query}%')
            ).all()

    return render_template('admin/search.html',
        query=query,
        search_type=search_type,
        student_results=student_results,
        company_results=company_results
    )
