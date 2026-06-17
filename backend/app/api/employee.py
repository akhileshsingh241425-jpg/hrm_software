import uuid; from datetime import datetime
from flask import Blueprint, request, jsonify, g
from app import db
from app.models import Employee, EmployeeEducation, EmployeeDocument, WorkHistory, Dependent, Skill, Company
from sqlalchemy import or_

emp_bp = Blueprint('employees', __name__)

def paginate(q):
    page = request.args.get('page', 1, type=int); per_page = min(request.args.get('per_page', 20, type=int), 100)
    p = q.paginate(page=page, per_page=per_page, error_out=False)
    return {'items': p.items, 'total': p.total, 'page': p.page, 'per_page': p.per_page, 'pages': p.pages}

# ─── EMPLOYEE CRUD ───
@emp_bp.route('', methods=['GET'])
def list_employees():
    q = Employee.query.filter_by(company_id=g.company_id)
    s = request.args.get('search', '').strip(); dept = request.args.get('department_id'); desig = request.args.get('designation_id')
    status = request.args.get('status'); emp_type = request.args.get('employment_type')
    if s: q = q.filter(or_(Employee.first_name.ilike(f'%{s}%'), Employee.last_name.ilike(f'%{s}%'), Employee.employee_code.ilike(f'%{s}%'), Employee.phone.ilike(f'%{s}%'), Employee.email_official.ilike(f'%{s}%')))
    if dept: q = q.filter_by(department_id=dept)
    if desig: q = q.filter_by(designation_id=desig)
    if status: q = q.filter_by(status=status)
    if emp_type: q = q.filter_by(employment_type=emp_type)
    q = q.order_by(Employee.created_at.desc())
    r = paginate(q)
    return jsonify({'data': [e.to_dict() for e in r['items']], 'meta': {k:v for k,v in r.items() if k != 'items'}}), 200

@emp_bp.route('/<eid>', methods=['GET'])
def get_employee(eid):
    e = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not e: return jsonify({'error': 'Not found'}), 404
    return jsonify({'data': e.to_dict(full=True)}), 200

# ─── EMPLOYEE 360 PROFILE (aggregated) ───
@emp_bp.route('/<eid>/profile', methods=['GET'])
def employee_profile(eid):
    from datetime import date
    from app.models import (
        Attendance, LeaveType, LeaveApplication, SalarySlip, EmployeeLoan,
        Bonus, PerformanceReview, Goal, Feedback360
    )
    e = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not e:
        return jsonify({'error': 'Not found'}), 404

    today = date.today()
    month, year = today.month, today.year

    # ----- Attendance (this month + recent) -----
    month_records = Attendance.query.filter(
        Attendance.employee_id == eid,
        db.extract('month', Attendance.date) == month,
        db.extract('year', Attendance.date) == year,
    ).all()
    present = sum(1 for r in month_records if r.status in ('present', 'late', 'half_day'))
    absent = sum(1 for r in month_records if r.status == 'absent')
    late = sum(1 for r in month_records if r.status == 'late')
    leave_marked = sum(1 for r in month_records if r.status == 'leave')
    total_marked = len(month_records)
    recent_att = Attendance.query.filter_by(employee_id=eid).order_by(Attendance.date.desc()).limit(10).all()
    attendance = {
        'month': month, 'year': year,
        'present': present, 'absent': absent, 'late': late, 'on_leave': leave_marked,
        'total_marked': total_marked,
        'percentage': round(present / total_marked * 100, 1) if total_marked else 0,
        'recent': [{
            'id': r.id, 'date': r.date.isoformat(),
            'status': r.status,
            'check_in': r.check_in.strftime('%H:%M') if r.check_in else None,
            'check_out': r.check_out.strftime('%H:%M') if r.check_out else None,
            'late_minutes': r.late_minutes,
        } for r in recent_att],
    }

    # ----- Leave (balance per type + applications) -----
    leave_types = LeaveType.query.filter_by(company_id=g.company_id).all()
    balance = []
    total_left = 0
    for lt in leave_types:
        used = int(LeaveApplication.query.filter(
            LeaveApplication.employee_id == eid,
            LeaveApplication.leave_type_id == lt.id,
            LeaveApplication.status == 'approved',
            db.extract('year', LeaveApplication.from_date) == year,
        ).with_entities(db.func.sum(LeaveApplication.total_days)).scalar() or 0)
        avail = (lt.max_days_per_year or 0) - used
        total_left += avail
        balance.append({
            'leave_type_id': lt.id, 'leave_type': lt.name, 'code': lt.code,
            'total': lt.max_days_per_year or 0, 'used': used, 'available': avail,
        })
    apps = LeaveApplication.query.filter_by(employee_id=eid).order_by(LeaveApplication.applied_at.desc()).limit(10).all()
    leave = {
        'balance': balance, 'total_available': total_left,
        'applications': [{
            'id': a.id, 'leave_type_name': lt_map_name(a.leave_type_id),
            'from_date': a.from_date.isoformat(), 'to_date': a.to_date.isoformat(),
            'total_days': a.total_days, 'status': a.status, 'reason': a.reason,
        } for a in apps],
    }

    # ----- Payroll (recent slips + loans + bonuses) -----
    slips = SalarySlip.query.filter_by(employee_id=eid, company_id=g.company_id).order_by(
        SalarySlip.year.desc(), SalarySlip.month.desc()).limit(6).all()
    latest_net = float(slips[0].net_salary or 0) if slips else 0
    loans = EmployeeLoan.query.filter_by(employee_id=eid, company_id=g.company_id).all()
    bonuses = Bonus.query.filter_by(employee_id=eid, company_id=g.company_id).order_by(Bonus.created_at.desc()).limit(6).all()
    payroll = {
        'latest_net': latest_net,
        'slips': [{
            'id': s.id, 'month': s.month, 'year': s.year,
            'gross_earnings': float(s.gross_earnings or 0),
            'total_deductions': float(s.total_deductions or 0),
            'net_salary': float(s.net_salary or 0), 'status': s.status,
        } for s in slips],
        'loans': [{
            'id': l.id, 'loan_type': l.loan_type, 'amount': float(l.amount or 0),
            'emi_amount': float(l.emi_amount or 0), 'total_emis': l.total_emis,
            'paid_emis': l.paid_emis or 0,
            'remaining': float((l.amount or 0) - (l.emi_amount or 0) * (l.paid_emis or 0)),
            'status': l.status,
        } for l in loans],
        'bonuses': [{
            'id': b.id, 'bonus_type': b.bonus_type, 'amount': float(b.amount or 0),
            'month': b.month, 'year': b.year, 'paid': b.paid,
        } for b in bonuses],
    }

    # ----- Performance (reviews + goals + feedback) -----
    reviews = PerformanceReview.query.filter_by(employee_id=eid, company_id=g.company_id).order_by(
        PerformanceReview.created_at.desc()).all()
    rated = [float(r.overall_rating) for r in reviews if r.overall_rating]
    goals = Goal.query.filter_by(employee_id=eid).order_by(Goal.created_at.desc()).all()
    feedback = Feedback360.query.filter_by(employee_id=eid).order_by(Feedback360.submitted_at.desc()).all()
    performance = {
        'avg_rating': round(sum(rated) / len(rated), 2) if rated else None,
        'reviews': [{
            'id': r.id, 'review_type': r.review_type,
            'period_start': r.period_start.isoformat() if r.period_start else None,
            'period_end': r.period_end.isoformat() if r.period_end else None,
            'overall_rating': float(r.overall_rating) if r.overall_rating else None,
            'status': r.status, 'reviewer_comment': r.reviewer_comment,
        } for r in reviews],
        'goals': [{
            'id': go.id, 'title': go.title, 'goal_type': go.goal_type,
            'category': go.category, 'progress': go.progress, 'status': go.status,
            'end_date': go.end_date.isoformat() if go.end_date else None,
        } for go in goals],
        'feedback': [{
            'id': f.id, 'review_type': f.review_type, 'overall': f.overall,
            'communication': f.communication, 'teamwork': f.teamwork,
            'leadership': f.leadership, 'strengths': f.strengths,
        } for f in feedback],
    }

    return jsonify({'data': {
        'employee': e.to_dict(full=True),
        'attendance': attendance,
        'leave': leave,
        'payroll': payroll,
        'performance': performance,
    }}), 200

@emp_bp.route('', methods=['POST'])
def create_employee():
    d = request.json; code = d.get('employee_id') or d.get('employee_code') or generate_emp_code(g.company_id)
    # Ensure uniqueness of provided code
    if Employee.query.filter_by(employee_code=code).first():
        code = generate_emp_code(g.company_id)
    emp = Employee(id=str(uuid.uuid4()), company_id=g.company_id, employee_code=code,
        first_name=d.get('first_name'), middle_name=d.get('middle_name'), last_name=d.get('last_name'),
        gender=d.get('gender'), date_of_birth=parse_date(d.get('date_of_birth')), blood_group=d.get('blood_group'),
        nationality=d.get('nationality') or 'Indian',
        marital_status=d.get('marital_status'), phone=d.get('phone'),
        email_official=d.get('email_official') or d.get('email'),
        email_personal=d.get('email_personal'), department_id=d.get('department_id') or None,
        designation_id=d.get('designation_id') or None, job_title=d.get('job_title'), grade=d.get('grade'),
        date_of_joining=parse_date(d.get('date_of_joining')), employment_type=d.get('employment_type') or 'permanent',
        work_location=d.get('work_location'), reporting_to_id=d.get('reporting_to_id') or d.get('reporting_to') or None,
        years_of_experience=d.get('years_of_experience', 0), qualification=d.get('qualification'),
        bank_account_no=d.get('bank_account_no') or d.get('bank_account'), bank_name=d.get('bank_name'),
        ifsc_code=d.get('ifsc_code'),
        pf_uan=d.get('pf_uan') or d.get('uan_number'), esi_no=d.get('esi_no') or d.get('esi_number'),
        aadhaar_no=d.get('aadhaar_no'), pan_no=d.get('pan_no') or d.get('pan_number'),
        current_address=d.get('current_address') or d.get('address'), permanent_address=d.get('permanent_address'),
        city=d.get('city'), state=d.get('state'), pincode=d.get('pincode') or d.get('postal_code'),
        status=d.get('status') or 'active',
        emergency_contact_name=d.get('emergency_contact_name'), emergency_contact_phone=d.get('emergency_contact_phone'),
        photo_url=d.get('photo_url'),)
    db.session.add(emp); db.session.commit()
    return jsonify({'data': emp.to_dict(), 'message': 'Employee created', 'employee_code': code}), 201

@emp_bp.route('/<eid>', methods=['PUT'])
def update_employee(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp: return jsonify({'error': 'Not found'}), 404
    d = request.json
    # Map frontend alias names to model columns
    aliases = {
        'email': 'email_official', 'address': 'current_address', 'postal_code': 'pincode',
        'bank_account': 'bank_account_no', 'pan_number': 'pan_no', 'uan_number': 'pf_uan',
        'esi_number': 'esi_no', 'reporting_to': 'reporting_to_id',
    }
    for src, dst in aliases.items():
        if src in d and dst not in d:
            setattr(emp, dst, d[src] or None)
    fields = ['first_name','middle_name','last_name','gender','blood_group','marital_status','nationality','phone','email_official',
              'email_personal','department_id','designation_id','job_title','grade','employment_type','work_location',
              'reporting_to_id','years_of_experience','qualification','bank_account_no','bank_name','ifsc_code',
              'pf_uan','esi_no','aadhaar_no','pan_no','current_address','permanent_address','city','state','pincode',
              'emergency_contact_name','emergency_contact_relation','emergency_contact_phone','photo_url','status']
    for f in fields:
        if f in d: setattr(emp, f, d[f] if d[f] != '' else None)
    if d.get('date_of_birth'): emp.date_of_birth = parse_date(d['date_of_birth'])
    if d.get('date_of_joining'): emp.date_of_joining = parse_date(d['date_of_joining'])
    db.session.commit()
    return jsonify({'data': emp.to_dict(full=True), 'message': 'Updated'}), 200

@emp_bp.route('/<eid>', methods=['DELETE'])
def deactivate_employee(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp: return jsonify({'error': 'Not found'}), 404
    emp.status = 'inactive'; db.session.commit()
    return jsonify({'message': 'Deactivated'}), 200

# ─── EDUCATION ───
@emp_bp.route('/<eid>/education', methods=['GET', 'POST'])
def education(eid):
    if request.method == 'GET':
        return jsonify({'data': [e.to_dict() for e in EmployeeEducation.query.filter_by(employee_id=eid).all()]}), 200
    d = request.json; edu = EmployeeEducation(id=str(uuid.uuid4()), employee_id=eid, degree=d.get('degree'), institution=d.get('institution'), year=d.get('year') or None, percentage=d.get('percentage') or None, specialization=d.get('specialization'))
    db.session.add(edu); db.session.commit()
    return jsonify({'data': edu.to_dict(), 'message': 'Added'}), 201

# ─── DOCUMENTS ───
@emp_bp.route('/<eid>/documents', methods=['GET', 'POST'])
def documents(eid):
    if request.method == 'GET':
        return jsonify({'data': [d.to_dict() for d in EmployeeDocument.query.filter_by(employee_id=eid).all()]}), 200
    d = request.json; doc = EmployeeDocument(id=str(uuid.uuid4()), employee_id=eid, doc_type=d.get('doc_type') or d.get('document_type'), doc_name=d.get('doc_name') or d.get('document_name'), file_url=d.get('file_url',''), expiry_date=parse_date(d.get('expiry_date')))
    db.session.add(doc); db.session.commit()
    return jsonify({'data': {**doc.to_dict(), 'document_type': doc.doc_type, 'document_name': doc.doc_name}, 'message': 'Uploaded'}), 201

@emp_bp.route('/<eid>/documents/<did>/verify', methods=['POST'])
def verify_doc(eid, did):
    doc = EmployeeDocument.query.filter_by(id=did, employee_id=eid).first()
    if not doc: return jsonify({'error': 'Not found'}), 404
    doc.verified = True; doc.verified_by = 'system'; db.session.commit()
    return jsonify({'data': doc.to_dict(), 'message': 'Verified'}), 200

# ─── WORK HISTORY ───
@emp_bp.route('/<eid>/work-history', methods=['GET', 'POST'])
def work_history(eid):
    if request.method == 'GET':
        return jsonify({'data': [w.to_dict() for w in WorkHistory.query.filter_by(employee_id=eid).all()]}), 200
    d = request.json; w = WorkHistory(id=str(uuid.uuid4()), employee_id=eid, company_name=d['company_name'], designation=d.get('designation'), from_date=parse_date(d.get('from_date')), to_date=parse_date(d.get('to_date')), responsibilities=d.get('responsibilities'))
    db.session.add(w); db.session.commit()
    return jsonify({'data': w.to_dict(), 'message': 'Added'}), 201

# ─── DEPENDENTS ───
@emp_bp.route('/<eid>/dependents', methods=['GET', 'POST'])
def dependents(eid):
    if request.method == 'GET':
        return jsonify({'data': [d.to_dict() for d in Dependent.query.filter_by(employee_id=eid).all()]}), 200
    d = request.json; dep = Dependent(id=str(uuid.uuid4()), employee_id=eid, name=d['name'], relation=d['relation'], date_of_birth=parse_date(d.get('date_of_birth')))
    db.session.add(dep); db.session.commit()
    return jsonify({'data': dep.to_dict(), 'message': 'Added'}), 201

# ─── SKILLS ───
@emp_bp.route('/<eid>/skills', methods=['GET', 'POST'])
def skills(eid):
    if request.method == 'GET':
        return jsonify({'data': [{'id':s.id,'skill_name':s.skill_name,'category':s.category,'proficiency':s.proficiency,'years_experience':s.years_experience} for s in Skill.query.filter_by(employee_id=eid).all()]}), 200
    d = request.json; s = Skill(id=str(uuid.uuid4()), employee_id=eid, skill_name=d['skill_name'], category=d.get('category'), proficiency=d.get('proficiency', 3), years_experience=d.get('years_experience'))
    db.session.add(s); db.session.commit()
    return jsonify({'data': {'id':s.id,'skill_name':s.skill_name}, 'message': 'Added'}), 201

# ─── STATS ───
@emp_bp.route('/stats', methods=['GET'])
def stats():
    from app.models import Department
    total = Employee.query.filter_by(company_id=g.company_id, status='active').count()
    dept_wise = db.session.query(Department.name, db.func.count(Employee.id)).join(Employee, Employee.department_id==Department.id).filter(Employee.company_id==g.company_id, Employee.status=='active').group_by(Department.name).all()
    gender_wise = db.session.query(Employee.gender, db.func.count(Employee.id)).filter(Employee.company_id==g.company_id, Employee.status=='active').group_by(Employee.gender).all()
    type_wise = db.session.query(Employee.employment_type, db.func.count(Employee.id)).filter(Employee.company_id==g.company_id, Employee.status=='active').group_by(Employee.employment_type).all()
    return jsonify({'total': total, 'by_department': {(d[0] or 'Unassigned'):d[1] for d in dept_wise}, 'by_gender': {g[0] or 'unknown':g[1] for g in gender_wise}, 'by_type': {t[0] or 'unknown':t[1] for t in type_wise}}), 200

def generate_emp_code(company_id):
    last = Employee.query.filter_by(company_id=company_id).order_by(Employee.created_at.desc()).first()
    num = 1
    if last and last.employee_code:
        try: num = int(last.employee_code.split('-')[-1]) + 1
        except: num = 1
    return f'EMP-{num:04d}'

def parse_date(s):
    if not s: return None
    try: return datetime.strptime(s, '%Y-%m-%d').date()
    except: return None

def lt_map_name(leave_type_id):
    from app.models import LeaveType
    lt = LeaveType.query.get(leave_type_id) if leave_type_id else None
    return lt.name if lt else None
