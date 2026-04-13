from functools import wraps
from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Company, PlacementDrive, Application

company_bp = Blueprint('company', __name__)


# ─── Access Control ──────────────────────────────────────────────────────────

def company_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'company':
            flash('Company access required.', 'danger')
            return redirect(url_for('auth.login'))
        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company or company.approval_status != 'approved':
            flash('Your company account is not approved yet.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def _get_company():
    return Company.query.filter_by(user_id=current_user.id).first_or_404()


# ─── Dashboard ───────────────────────────────────────────────────────────────

@company_bp.route('/dashboard')
@login_required
@company_required
def dashboard():
    company = _get_company()
    drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(PlacementDrive.created_at.desc()).all()
    drive_stats = []
    for drive in drives:
        count = Application.query.filter_by(drive_id=drive.id).count()
        drive_stats.append({'drive': drive, 'applicant_count': count})
    return render_template('company/dashboard.html', company=company, drive_stats=drive_stats)


# ─── Profile ─────────────────────────────────────────────────────────────────

@company_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
@company_required
def edit_profile():
    company = _get_company()
    if request.method == 'POST':
        company.hr_name = request.form.get('hr_name', '').strip()
        company.hr_contact = request.form.get('hr_contact', '').strip()
        company.website = request.form.get('website', '').strip()
        company.industry = request.form.get('industry', '').strip()
        company.description = request.form.get('description', '').strip()
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('company.dashboard'))
    return render_template('company/edit_profile.html', company=company)


# ─── Drives ──────────────────────────────────────────────────────────────────

@company_bp.route('/drives')
@login_required
@company_required
def drives():
    company = _get_company()
    all_drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(PlacementDrive.created_at.desc()).all()
    return render_template('company/drives.html', drives=all_drives)


@company_bp.route('/drives/create', methods=['GET', 'POST'])
@login_required
@company_required
def create_drive():
    company = _get_company()
    if request.method == 'POST':
        job_title = request.form.get('job_title', '').strip()
        job_description = request.form.get('job_description', '').strip()
        eligibility_cgpa = request.form.get('eligibility_cgpa', '0').strip()
        eligibility_branch = request.form.get('eligibility_branch', 'All').strip()
        package_lpa = request.form.get('package_lpa', '').strip()
        location = request.form.get('location', '').strip()
        deadline_str = request.form.get('deadline', '').strip()

        if not job_title:
            flash('Job title is required.', 'danger')
            return render_template('company/drive_form.html', drive=None, today=date.today())

        try:
            cgpa_val = float(eligibility_cgpa)
        except ValueError:
            cgpa_val = 0.0

        try:
            pkg_val = float(package_lpa) if package_lpa else None
        except ValueError:
            pkg_val = None

        try:
            deadline_val = date.fromisoformat(deadline_str) if deadline_str else None
        except ValueError:
            deadline_val = None

        drive = PlacementDrive(
            company_id=company.id,
            job_title=job_title,
            job_description=job_description,
            eligibility_cgpa=cgpa_val,
            eligibility_branch=eligibility_branch or 'All',
            package_lpa=pkg_val,
            location=location,
            deadline=deadline_val,
            status='pending'
        )
        db.session.add(drive)
        db.session.commit()
        flash('Placement drive submitted for admin approval.', 'success')
        return redirect(url_for('company.drives'))

    return render_template('company/drive_form.html', drive=None, today=date.today())


@company_bp.route('/drives/<int:drive_id>/edit', methods=['GET', 'POST'])
@login_required
@company_required
def edit_drive(drive_id):
    company = _get_company()
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()

    if request.method == 'POST':
        drive.job_title = request.form.get('job_title', drive.job_title).strip()
        drive.job_description = request.form.get('job_description', drive.job_description).strip()
        try:
            drive.eligibility_cgpa = float(request.form.get('eligibility_cgpa', drive.eligibility_cgpa))
        except ValueError:
            pass
        drive.eligibility_branch = request.form.get('eligibility_branch', drive.eligibility_branch).strip()
        try:
            pkg = request.form.get('package_lpa', '')
            drive.package_lpa = float(pkg) if pkg else None
        except ValueError:
            pass
        drive.location = request.form.get('location', drive.location).strip()
        deadline_str = request.form.get('deadline', '')
        try:
            drive.deadline = date.fromisoformat(deadline_str) if deadline_str else drive.deadline
        except ValueError:
            pass
        # Editing resets to pending for re-approval
        drive.status = 'pending'
        db.session.commit()
        flash('Drive updated and submitted for re-approval.', 'success')
        return redirect(url_for('company.drives'))

    return render_template('company/drive_form.html', drive=drive, today=date.today())


@company_bp.route('/drives/<int:drive_id>/close', methods=['POST'])
@login_required
@company_required
def close_drive(drive_id):
    company = _get_company()
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    drive.status = 'closed'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" has been closed.', 'info')
    return redirect(url_for('company.drives'))


@company_bp.route('/drives/<int:drive_id>/delete', methods=['POST'])
@login_required
@company_required
def delete_drive(drive_id):
    company = _get_company()
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    title = drive.job_title
    db.session.delete(drive)
    db.session.commit()
    flash(f'Drive "{title}" deleted.', 'danger')
    return redirect(url_for('company.drives'))


# ─── Applicants ──────────────────────────────────────────────────────────────

@company_bp.route('/drives/<int:drive_id>/applicants')
@login_required
@company_required
def applicants(drive_id):
    company = _get_company()
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    status_filter = request.args.get('status', 'all')
    query = Application.query.filter_by(drive_id=drive.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    apps = query.order_by(Application.applied_at.asc()).all()
    return render_template('company/applicants.html', drive=drive, applications=apps, status_filter=status_filter)


@company_bp.route('/applications/<int:app_id>/update', methods=['POST'])
@login_required
@company_required
def update_application(app_id):
    app = Application.query.get_or_404(app_id)
    company = _get_company()
    # Verify the application belongs to one of this company's drives
    if app.drive.company_id != company.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))
    new_status = request.form.get('status', app.status)
    if new_status in ('applied', 'shortlisted', 'selected', 'rejected'):
        app.status = new_status
        app.notes = request.form.get('notes', app.notes or '').strip()
        db.session.commit()
        flash(f'Application status updated to "{new_status}".', 'success')
    return redirect(url_for('company.applicants', drive_id=app.drive_id))
