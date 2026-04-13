from flask import Blueprint, jsonify
from flask_restful import Api, Resource
from models import Student, Company, PlacementDrive, Application

api_bp = Blueprint('api', __name__)
api = Api(api_bp)


class StudentListResource(Resource):
    def get(self):
        students = Student.query.all()
        return jsonify([{
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'branch': s.branch,
            'cgpa': s.cgpa,
            'phone': s.phone,
            'email': s.user.email if s.user else None,
            'created_at': s.created_at.isoformat() if s.created_at else None
        } for s in students])


class StudentResource(Resource):
    def get(self, student_id):
        s = Student.query.get_or_404(student_id)
        return jsonify({
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'branch': s.branch,
            'cgpa': s.cgpa,
            'phone': s.phone,
            'email': s.user.email if s.user else None,
            'applications': [{
                'application_id': a.id,
                'drive_id': a.drive_id,
                'job_title': a.drive.job_title,
                'status': a.status,
                'applied_at': a.applied_at.isoformat()
            } for a in s.applications]
        })


class CompanyListResource(Resource):
    def get(self):
        companies = Company.query.all()
        return jsonify([{
            'id': c.id,
            'company_name': c.company_name,
            'industry': c.industry,
            'hr_name': c.hr_name,
            'website': c.website,
            'approval_status': c.approval_status,
            'created_at': c.created_at.isoformat() if c.created_at else None
        } for c in companies])


class CompanyResource(Resource):
    def get(self, company_id):
        c = Company.query.get_or_404(company_id)
        return jsonify({
            'id': c.id,
            'company_name': c.company_name,
            'industry': c.industry,
            'hr_name': c.hr_name,
            'hr_contact': c.hr_contact,
            'website': c.website,
            'description': c.description,
            'approval_status': c.approval_status,
            'drives': [{
                'drive_id': d.id,
                'job_title': d.job_title,
                'status': d.status,
                'deadline': str(d.deadline) if d.deadline else None
            } for d in c.drives]
        })


class DriveListResource(Resource):
    def get(self):
        drives = PlacementDrive.query.all()
        return jsonify([{
            'id': d.id,
            'job_title': d.job_title,
            'company': d.company.company_name,
            'company_id': d.company_id,
            'location': d.location,
            'package_lpa': d.package_lpa,
            'eligibility_cgpa': d.eligibility_cgpa,
            'eligibility_branch': d.eligibility_branch,
            'deadline': str(d.deadline) if d.deadline else None,
            'status': d.status,
            'created_at': d.created_at.isoformat() if d.created_at else None
        } for d in drives])


class DriveResource(Resource):
    def get(self, drive_id):
        d = PlacementDrive.query.get_or_404(drive_id)
        return jsonify({
            'id': d.id,
            'job_title': d.job_title,
            'job_description': d.job_description,
            'company': d.company.company_name,
            'company_id': d.company_id,
            'location': d.location,
            'package_lpa': d.package_lpa,
            'eligibility_cgpa': d.eligibility_cgpa,
            'eligibility_branch': d.eligibility_branch,
            'deadline': str(d.deadline) if d.deadline else None,
            'status': d.status,
            'total_applicants': len(d.applications)
        })


class ApplicationListResource(Resource):
    def get(self):
        apps = Application.query.all()
        return jsonify([{
            'id': a.id,
            'student_id': a.student_id,
            'student_name': a.student.name,
            'drive_id': a.drive_id,
            'job_title': a.drive.job_title,
            'company': a.drive.company.company_name,
            'status': a.status,
            'applied_at': a.applied_at.isoformat() if a.applied_at else None
        } for a in apps])


class ApplicationResource(Resource):
    def get(self, app_id):
        a = Application.query.get_or_404(app_id)
        return jsonify({
            'id': a.id,
            'student_id': a.student_id,
            'student_name': a.student.name,
            'roll_no': a.student.roll_no,
            'drive_id': a.drive_id,
            'job_title': a.drive.job_title,
            'company': a.drive.company.company_name,
            'status': a.status,
            'notes': a.notes,
            'applied_at': a.applied_at.isoformat() if a.applied_at else None
        })


# Register resources
api.add_resource(StudentListResource, '/students')
api.add_resource(StudentResource, '/students/<int:student_id>')
api.add_resource(CompanyListResource, '/companies')
api.add_resource(CompanyResource, '/companies/<int:company_id>')
api.add_resource(DriveListResource, '/drives')
api.add_resource(DriveResource, '/drives/<int:drive_id>')
api.add_resource(ApplicationListResource, '/applications')
api.add_resource(ApplicationResource, '/applications/<int:app_id>')
