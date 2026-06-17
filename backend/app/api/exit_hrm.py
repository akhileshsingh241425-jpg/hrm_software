from flask import Blueprint, request, jsonify, g
from app import db
from app.models import EmployeeExit, ExitClearance, ExitInterview, Employee
import uuid
from datetime import datetime

exit_bp = Blueprint('exit', __name__)


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def exit_to_dict(x):
    clearances = ExitClearance.query.filter_by(exit_id=x.id).all()
    emp = Employee.query.get(x.employee_id)
    return {
        'id': x.id, 'employee_id': x.employee_id,
        'employee_name': emp.full_name if emp else None,
        'resignation_date': x.resignation_date.isoformat() if x.resignation_date else None,
        'last_working_date': x.last_working_date.isoformat() if x.last_working_date else None,
        'exit_date': x.last_working_date.isoformat() if x.last_working_date else (x.resignation_date.isoformat() if x.resignation_date else None),
        'reason': x.reason, 'exit_type': x.exit_type, 'status': x.status,
        'notice_period_days': x.notice_period_days,
        'encashment': float(x.leave_encashment or 0),
        'notice_pay': float(x.notice_pay_deduction or 0),
        'gratuity_amount': float(x.gratuity_amount or 0),
        'final_settlement': float(x.settlement_amount or 0),
        'full_final_settled': x.full_final_settled,
        'clearances': [{
            'id': c.id, 'clearance_type': c.department, 'item': c.item,
            'cleared_by': c.cleared_by, 'is_cleared': c.is_cleared,
            'comments': c.remarks,
        } for c in clearances],
    }


@exit_bp.route('', methods=['GET', 'POST'])
def exits():
    if request.method == 'GET':
        q = EmployeeExit.query.filter_by(company_id=g.company_id)
        s = request.args.get('status')
        e = request.args.get('employee_id')
        if s:
            q = q.filter_by(status=s)
        if e:
            q = q.filter_by(employee_id=e)
        q = q.order_by(EmployeeExit.created_at.desc()).all()
        return jsonify({'data': [exit_to_dict(x) for x in q]}), 200
    d = request.json
    if not d.get('employee_id'):
        return jsonify({'error': 'Employee is required'}), 400
    # UI may send exit_date for the last working day
    resignation_date = _parse_date(d.get('resignation_date') or d.get('exit_date'))
    last_working_date = _parse_date(d.get('last_working_date') or d.get('exit_date'))
    x = EmployeeExit(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=d['employee_id'],
        resignation_date=resignation_date, last_working_date=last_working_date,
        reason=d.get('reason') or d.get('comments'),
        exit_type=d.get('exit_type', 'resign'),
        notice_period_days=d.get('notice_period_days'), status='pending'
    )
    db.session.add(x)
    emp = Employee.query.get(d['employee_id'])
    if emp:
        emp.status = 'resigned'
        emp.resign_date = resignation_date
        emp.resign_reason = d.get('reason')
    db.session.commit()
    return jsonify({'data': exit_to_dict(x), 'message': 'Exit recorded'}), 201


@exit_bp.route('/<xid>/clearance', methods=['POST'])
def add_clearance(xid):
    x = EmployeeExit.query.filter_by(id=xid, company_id=g.company_id).first()
    if not x:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    c = ExitClearance(
        id=str(uuid.uuid4()), exit_id=xid,
        department=d.get('clearance_type') or d.get('department'),
        item=d.get('item') or d.get('clearance_type') or 'Clearance',
        is_cleared=d.get('is_cleared', True),
        cleared_by=d.get('cleared_by'),
        cleared_date=datetime.utcnow(),
        remarks=d.get('comments') or d.get('remarks')
    )
    db.session.add(c)
    # Mark exit progress
    if x.status == 'pending':
        x.status = 'clearance_done'
    db.session.commit()
    return jsonify({'data': exit_to_dict(x), 'message': 'Clearance updated'}), 200


@exit_bp.route('/<xid>/settle', methods=['POST'])
def settle(xid):
    x = EmployeeExit.query.filter_by(id=xid, company_id=g.company_id).first()
    if not x:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    x.leave_encashment = d.get('encashment', d.get('leave_encashment', 0)) or 0
    x.notice_pay_deduction = d.get('notice_pay', d.get('notice_pay_deduction', 0)) or 0
    x.gratuity_amount = d.get('gratuity_amount', 0) or 0
    net = (
        float(x.leave_encashment or 0)
        + float(d.get('other_payments', 0) or 0)
        + float(x.gratuity_amount or 0)
        - float(x.notice_pay_deduction or 0)
        - float(d.get('other_deductions', 0) or 0)
    )
    if d.get('final_settlement'):
        net = float(d.get('final_settlement'))
    x.settlement_amount = net
    x.full_final_settled = True
    x.status = 'settled'
    db.session.commit()
    return jsonify({'data': exit_to_dict(x), 'message': 'Full & final settled'}), 200
