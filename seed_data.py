from app import create_app
from models import db, User, Student, Company, PlacementDrive, Application
from werkzeug.security import generate_password_hash
from datetime import date, timedelta

app = create_app()

def seed():
    with app.app_context():
        # Clear existing non-admin data if any (optional, but let's just add)
        
        # Hashing method must match the fix we just applied
        HASH_METHOD = 'pbkdf2:sha256'

        # 1. Add Companies
        companies_data = [
            {'name': 'Google', 'user': 'google', 'email': 'hr@google.com'},
            {'name': 'Microsoft', 'user': 'microsoft', 'email': 'hr@microsoft.com'},
            {'name': 'Amazon', 'user': 'amazon', 'email': 'hr@amazon.com'}
        ]
        
        seeded_companies = []
        for c in companies_data:
            if not User.query.filter_by(username=c['user']).first():
                user = User(username=c['user'], email=c['email'], role='company', 
                            password_hash=generate_password_hash('Company@123', method=HASH_METHOD))
                db.session.add(user)
                db.session.flush()
                company = Company(user_id=user.id, company_name=c['name'], hr_name=f"{c['name']} HR", 
                                  approval_status='approved', website=f"https://{c['name'].lower()}.com")
                db.session.add(company)
                seeded_companies.append(company)
        
        # 2. Add Students
        students_data = [
            {'name': 'Arjun Mehta', 'user': 'arjun', 'roll': 'CS101', 'branch': 'CSE', 'cgpa': 9.2},
            {'name': 'Priya Rai', 'user': 'priya', 'roll': 'CS102', 'branch': 'CSE', 'cgpa': 8.8},
            {'name': 'Siddharth V', 'user': 'sid', 'roll': 'EC201', 'branch': 'ECE', 'cgpa': 8.5},
            {'name': 'Ananya S', 'user': 'ananya', 'roll': 'EC202', 'branch': 'ECE', 'cgpa': 7.9},
            {'name': 'Rohan Das', 'user': 'rohan', 'roll': 'ME301', 'branch': 'Mech', 'cgpa': 8.1}
        ]
        
        seeded_students = []
        for s in students_data:
            if not User.query.filter_by(username=s['user']).first():
                user = User(username=s['user'], email=f"{s['user']}@edu.com", role='student',
                            password_hash=generate_password_hash('Student@123', method=HASH_METHOD))
                db.session.add(user)
                db.session.flush()
                student = Student(user_id=user.id, name=s['name'], roll_no=s['roll'], 
                                  branch=s['branch'], cgpa=s['cgpa'], phone='9876543210')
                db.session.add(student)
                seeded_students.append(student)

        db.session.commit()

        # 3. Add Placement Drives
        if seeded_companies and seeded_students:
            # Drive 1: Google
            if not PlacementDrive.query.filter_by(job_title='Software Engineer').first():
                d1 = PlacementDrive(company_id=seeded_companies[0].id, job_title='Software Engineer', 
                                    eligibility_cgpa=8.5, eligibility_branch='CSE, ECE', 
                                    deadline=date.today() + timedelta(days=10), status='approved')
                db.session.add(d1)
                db.session.flush()
                
                # Sample Application
                a1 = Application(student_id=seeded_students[0].id, drive_id=d1.id, status='shortlisted')
                db.session.add(a1)

            # Drive 2: Amazon
            if not PlacementDrive.query.filter_by(job_title='Systems Analyst').first():
                d2 = PlacementDrive(company_id=seeded_companies[2].id, job_title='Systems Analyst', 
                                    eligibility_cgpa=7.5, eligibility_branch='All', 
                                    deadline=date.today() + timedelta(days=5), status='approved')
                db.session.add(d2)
        
        db.session.commit()
        print("Successfully seeded companies, students, and drives.")

if __name__ == '__main__':
    seed()
