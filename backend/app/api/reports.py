from flask import Blueprint, request, jsonify, g
from app import db
from app.models import Employee, Department, Attendance, LeaveApplication, SalarySlip
from datetime import date, timedelta, datetime

report_bp = Blueprint('reports', __name__)


@report_bp.route('/dashboard', methods=['GET'])
def dashboard():
    today = date.today()
    total_employees = Employee.query.filter_by(company_id=g.company_id, status='active').count()
    departments = Department.query.filter_by(company_id=g.company_id, status='active').count()

    # Attendance today
    today_records = Attendance.query.filter_by(company_id=g.company_id, date=today).all()
    present_today = sum(1 for r in today_records if r.status in ('present', 'late', 'half_day'))
    on_leave_today = sum(1 for r in today_records if r.status == 'leave')
    attendance_pct = round(present_today / total_employees * 100, 1) if total_employees else 0

    # Pending approvals (leave applications)
    pending_approvals = LeaveApplication.query.filter_by(
        company_id=g.company_id, status='pending'
    ).count()

    # Also count leave applications spanning today as "on leave" if not marked in attendance
    if on_leave_today == 0:
        on_leave_today = LeaveApplication.query.filter(
            LeaveApplication.company_id == g.company_id,
            LeaveApplication.status == 'approved',
            LeaveApplication.from_date <= today,
            LeaveApplication.to_date >= today,
        ).count()

    # Salary processed this month
    salary_this_month = db.session.query(
        db.func.coalesce(db.func.sum(SalarySlip.net_salary), 0)
    ).filter(
        SalarySlip.company_id == g.company_id,
        SalarySlip.month == today.month,
        SalarySlip.year == today.year,
    ).scalar() or 0

    # Birthdays this month
    birthdays = Employee.query.filter(
        Employee.company_id == g.company_id,
        Employee.status == 'active',
        Employee.date_of_birth.isnot(None),
        db.extract('month', Employee.date_of_birth) == today.month,
    ).count()

    return jsonify({
        'data': {
            'total_employees': total_employees,
            'departments': departments,
            'attendance_today': attendance_pct,
            'pending_approvals': pending_approvals,
            'on_leave_today': on_leave_today,
            'salary_this_month': float(salary_this_month),
            'birthdays_this_month': birthdays,
        }
    }), 200


@report_bp.route('/headcount', methods=['GET'])
def headcount():
    total = Employee.query.filter_by(company_id=g.company_id).count()
    active = Employee.query.filter_by(company_id=g.company_id, status='active').count()

    dept_rows = db.session.query(
        Department.name, db.func.count(Employee.id)
    ).join(
        Employee, Employee.department_id == Department.id
    ).filter(
        Employee.company_id == g.company_id, Employee.status == 'active'
    ).group_by(Department.name).all()

    gender_rows = db.session.query(
        Employee.gender, db.func.count(Employee.id)
    ).filter(
        Employee.company_id == g.company_id, Employee.status == 'active'
    ).group_by(Employee.gender).all()

    type_rows = db.session.query(
        Employee.employment_type, db.func.count(Employee.id)
    ).filter(
        Employee.company_id == g.company_id, Employee.status == 'active'
    ).group_by(Employee.employment_type).all()

    return jsonify({
        'data': {
            'total': total, 'active': active,
            'by_department': {(d or 'Unassigned'): c for d, c in dept_rows},
            'by_gender': {(gd or 'unknown'): c for gd, c in gender_rows},
            'by_type': {(t or 'unknown'): c for t, c in type_rows},
        }
    }), 200


@report_bp.route('/birthdays', methods=['GET'])
def birthdays():
    month = request.args.get('month', date.today().month, type=int)
    employees = Employee.query.filter(
        Employee.company_id == g.company_id,
        Employee.status == 'active',
        Employee.date_of_birth.isnot(None),
        db.extract('month', Employee.date_of_birth) == month,
    ).all()
    return jsonify({
        'data': [{
            'id': e.id, 'name': e.full_name,
            'date_of_birth': e.date_of_birth.isoformat() if e.date_of_birth else None,
            'department': e.department.name if e.department else None,
        } for e in employees]
    }), 200


@report_bp.route('/attendance-summary', methods=['GET'])
def attendance_summary():
    m = request.args.get('month', date.today().month)
    y = request.args.get('year', date.today().year)
    records = Attendance.query.filter(
        Attendance.company_id == g.company_id,
        db.extract('month', Attendance.date) == int(m),
        db.extract('year', Attendance.date) == int(y)
    ).all()
    present = sum(1 for r in records if r.status == 'present')
    absent = sum(1 for r in records if r.status == 'absent')
    late = sum(1 for r in records if r.status == 'late')
    half_day = sum(1 for r in records if r.status == 'half_day')
    return jsonify({
        'data': {
            'month': int(m), 'year': int(y),
            'present': present, 'absent': absent,
            'late': late, 'half_day': half_day,
            'total': len(records)
        }
    }), 200


@report_bp.route('/leave-summary', methods=['GET'])
def leave_summary():
    m = request.args.get('month', date.today().month)
    y = request.args.get('year', date.today().year)
    leaves = LeaveApplication.query.filter(
        LeaveApplication.company_id == g.company_id,
        db.extract('month', LeaveApplication.applied_at) == int(m),
        db.extract('year', LeaveApplication.applied_at) == int(y)
    ).all()
    approved = sum(1 for l in leaves if l.status == 'approved')
    pending = sum(1 for l in leaves if l.status == 'pending')
    rejected = sum(1 for l in leaves if l.status == 'rejected')
    return jsonify({
        'data': {
            'month': int(m), 'year': int(y),
            'approved': approved, 'pending': pending,
            'rejected': rejected, 'total': len(leaves)
        }
    }), 200
