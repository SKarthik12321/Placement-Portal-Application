import os
import re
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Student, PlacementDrive, Application

student_bp = Blueprint('student', __name__)


# ─── Access Control ──────────────────────────────────────────────────────────

def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Student access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def _get_student():
    return Student.query.filter_by(user_id=current_user.id).first_or_404()


def _allowed_file(filename):
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'doc', 'docx'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


# ─── Dashboard ───────────────────────────────────────────────────────────────

@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    student = _get_student()
    from datetime import date
    approved_drives = PlacementDrive.query.filter_by(status='approved').order_by(PlacementDrive.created_at.desc()).all()
    # Filter out expired drives
    active_drives = [d for d in approved_drives if d.deadline is None or d.deadline >= date.today()]
    my_applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
    applied_drive_ids = {a.drive_id for a in my_applications}
    return render_template('student/dashboard.html',
        student=student,
        active_drives=active_drives[:5],
        my_applications=my_applications[:5],
        applied_drive_ids=applied_drive_ids
    )


# ─── Browse Drives ────────────────────────────────────────────────────────────

@student_bp.route('/drives')
@login_required
@student_required
def drives():
    student = _get_student()
    from datetime import date
    approved_drives = PlacementDrive.query.filter_by(status='approved').order_by(PlacementDrive.created_at.desc()).all()
    my_applications = Application.query.filter_by(student_id=student.id).all()
    applied_drive_ids = {a.drive_id for a in my_applications}
    return render_template('student/drives.html',
        drives=approved_drives,
        student=student,
        applied_drive_ids=applied_drive_ids,
        today=date.today()
    )


# ─── Apply for Drive ──────────────────────────────────────────────────────────

@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@login_required
@student_required
def apply(drive_id):
    student = _get_student()
    drive = PlacementDrive.query.filter_by(id=drive_id, status='approved').first_or_404()

    # Check duplicate
    existing = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
    if existing:
        flash('You have already applied for this drive.', 'warning')
        return redirect(url_for('student.drives'))

    application = Application(student_id=student.id, drive_id=drive_id, status='applied')
    db.session.add(application)
    db.session.commit()
    flash(f'Successfully applied for "{drive.job_title}"!', 'success')
    return redirect(url_for('student.applications'))


# ─── Application History ──────────────────────────────────────────────────────

@student_bp.route('/applications')
@login_required
@student_required
def applications():
    student = _get_student()
    status_filter = request.args.get('status', 'all')
    query = Application.query.filter_by(student_id=student.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    my_applications = query.order_by(Application.applied_at.desc()).all()
    return render_template('student/applications.html', applications=my_applications, status_filter=status_filter)


# ─── Profile ─────────────────────────────────────────────────────────────────

@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@student_required
def profile():
    student = _get_student()
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        if phone:
            if not re.fullmatch(r'[6-9][0-9]{9}', phone):
                flash('Phone must be exactly 10 digits starting with 6, 7, 8 or 9 (no country code).', 'danger')
                return render_template('student/profile.html', student=student)
        student.name = request.form.get('name', student.name).strip()
        student.phone = phone
        student.branch = request.form.get('branch', student.branch or '').strip()
        student.about = request.form.get('about', student.about or '').strip()
        try:
            cgpa = float(request.form.get('cgpa', student.cgpa))
            if 0.0 <= cgpa <= 10.0:
                student.cgpa = cgpa
            else:
                flash('CGPA must be between 0 and 10.', 'danger')
                return render_template('student/profile.html', student=student)
        except ValueError:
            flash('Invalid CGPA.', 'danger')
            return render_template('student/profile.html', student=student)

        # Resume upload
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename and _allowed_file(file.filename):
                filename = secure_filename(f"resume_{student.id}_{file.filename}")
                upload_folder = current_app.config['UPLOAD_FOLDER']
                os.makedirs(upload_folder, exist_ok=True)
                file.save(os.path.join(upload_folder, filename))
                student.resume_filename = filename
            elif file and file.filename:
                flash('Only PDF, DOC, DOCX files are allowed.', 'danger')
                return render_template('student/profile.html', student=student)

        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', student=student)
