from flask import Blueprint, request, jsonify, g
from app import db
from app.models import JobPosting, JobApplication, Interview, OnboardingTask, Employee, Department
import uuid
from datetime import datetime

recruit_bp = Blueprint('recruitment', __name__)


def job_to_dict(self):
    dept = Department.query.get(self.department_id) if self.department_id else None
    return {
        'id': self.id, 'title': self.title, 'department_id': self.department_id,
        'department': dept.name if dept else None,
        'description': self.description, 'requirements': self.requirements,
        'vacancies': self.vacancies, 'employment_type': self.employment_type,
        'min_experience': self.min_experience,
        'max_salary': float(self.max_salary) if self.max_salary else None,
        'location': self.location, 'status': self.status,
        'closing_date': self.closing_date.isoformat() if self.closing_date else None,
        'created_at': self.created_at.isoformat() if self.created_at else None,
    }
JobPosting.to_dict = job_to_dict


@recruit_bp.route('/jobs', methods=['GET', 'POST'])
def jobs():
    if request.method == 'GET':
        q = JobPosting.query.filter_by(company_id=g.company_id)
        status = request.args.get('status')
        if status:
            q = q.filter_by(status=status)
        return jsonify({'data': [j.to_dict() for j in q.order_by(JobPosting.created_at.desc()).all()]}), 200
    d = request.json
    # department may come as a name or an id from the UI
    department_id = d.get('department_id')
    if not department_id and d.get('department'):
        dept = Department.query.filter_by(company_id=g.company_id, name=d['department']).first()
        department_id = dept.id if dept else None
    j = JobPosting(
        id=str(uuid.uuid4()), company_id=g.company_id, title=d['title'],
        department_id=department_id, description=d.get('description'),
        requirements=d.get('requirements'), vacancies=d.get('vacancies', 1),
        employment_type=d.get('employment_type'), min_experience=d.get('min_experience'),
        max_salary=d.get('max_salary'), location=d.get('location'),
        status=d.get('status', 'active'), posted_date=datetime.utcnow(),
        closing_date=datetime.strptime(d['closing_date'], '%Y-%m-%d').date() if d.get('closing_date') else None
    )
    db.session.add(j)
    db.session.commit()
    return jsonify({'data': j.to_dict(), 'message': 'Job posted'}), 201


@recruit_bp.route('/applications', methods=['GET', 'POST'])
def applications():
    if request.method == 'GET':
        q = JobApplication.query.filter_by(company_id=g.company_id)
        status = request.args.get('status')
        jid = request.args.get('job_id') or request.args.get('job_posting_id')
        if status:
            q = q.filter_by(status=status)
        if jid:
            q = q.filter_by(job_posting_id=jid)
        q = q.order_by(JobApplication.applied_at.desc()).all()
        return jsonify({'data': [{
            'id': a.id, 'job_posting_id': a.job_posting_id,
            'applicant_name': a.applicant_name, 'candidate_name': a.applicant_name,
            'phone': a.phone, 'email': a.email, 'qualification': a.qualification,
            'experience_years': a.experience_years, 'status': a.status,
            'rating': a.rating, 'notes': a.interview_notes,
            'applied_at': a.applied_at.isoformat() if a.applied_at else None
        } for a in q]}), 200
    d = request.json
    a = JobApplication(
        id=str(uuid.uuid4()), company_id=g.company_id,
        job_posting_id=d.get('job_posting_id'),
        applicant_name=d.get('applicant_name') or d.get('candidate_name'),
        email=d.get('email'), phone=d.get('phone'), resume_url=d.get('resume_url'),
        cover_letter=d.get('resume_text') or d.get('cover_letter'),
        qualification=d.get('qualification'), experience_years=d.get('experience_years'),
        current_ctc=d.get('current_ctc'), expected_ctc=d.get('expected_ctc'),
        status=d.get('status', 'applied')
    )
    db.session.add(a)
    db.session.commit()
    return jsonify({'data': {
        'id': a.id, 'job_posting_id': a.job_posting_id,
        'applicant_name': a.applicant_name, 'candidate_name': a.applicant_name,
        'email': a.email, 'phone': a.phone, 'status': a.status,
        'applied_at': a.applied_at.isoformat() if a.applied_at else None,
    }, 'message': 'Application received'}), 201


@recruit_bp.route('/applications/<aid>/status', methods=['PUT'])
def update_app_status(aid):
    app = JobApplication.query.filter_by(id=aid, company_id=g.company_id).first()
    if not app:
        return jsonify({'error': 'Not found'}), 404
    app.status = request.json['status']
    if 'notes' in request.json:
        app.interview_notes = request.json.get('notes')
    if 'rating' in request.json:
        app.rating = request.json.get('rating')
    if request.json.get('interview_date'):
        app.interview_date = datetime.fromisoformat(request.json['interview_date'])
    db.session.commit()
    return jsonify({'data': {'id': app.id, 'status': app.status}, 'message': 'Updated'}), 200


@recruit_bp.route('/onboarding', methods=['GET', 'POST'])
def onboarding():
    if request.method == 'GET':
        tasks = OnboardingTask.query.filter_by(company_id=g.company_id).all()
        return jsonify({'data': [{
            'id': o.id, 'employee_id': o.employee_id,
            'employee_name': Employee.query.get(o.employee_id).full_name if o.employee_id and Employee.query.get(o.employee_id) else None,
            'task_name': o.task_name,
            'is_completed': o.is_completed,
            'status': 'completed' if o.is_completed else 'pending',
            'remarks': o.remarks
        } for o in tasks]}), 200
    d = request.json
    o = OnboardingTask(
        id=str(uuid.uuid4()), company_id=g.company_id,
        employee_id=d['employee_id'], task_name=d['task_name'],
        assigned_to=d.get('assigned_to')
    )
    db.session.add(o)
    db.session.commit()
    return jsonify({'data': {
        'id': o.id, 'employee_id': o.employee_id, 'task_name': o.task_name,
        'status': 'pending', 'is_completed': False,
    }, 'message': 'Task added'}), 201
