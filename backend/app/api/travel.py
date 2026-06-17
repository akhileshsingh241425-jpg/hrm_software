from flask import Blueprint, request, jsonify, g
from app import db
from app.models import TravelRequest, TravelClaim, Employee
import uuid
from datetime import datetime

travel_bp = Blueprint('travel', __name__)

# Status lifecycle:
#   pending          -> employee submitted, awaiting HR
#   approved         -> HR approved (ready for accounts)
#   rejected         -> HR rejected
#   sent_to_accounts -> HR forwarded to accounts team for payment
#   paid             -> accounts team paid the reimbursement


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def request_to_dict(t):
    emp = Employee.query.get(t.employee_id)
    claims = TravelClaim.query.filter_by(travel_request_id=t.id).all()
    claim_total = sum(float(c.amount or 0) for c in claims)
    return {
        'id': t.id, 'employee_id': t.employee_id,
        'employee_name': emp.full_name if emp else None,
        'employee_code': emp.employee_code if emp else None,
        'department': emp.department.name if emp and emp.department else None,
        'from_location': t.from_location, 'to_location': t.to_location,
        'from_date': t.from_date.isoformat() if t.from_date else None,
        'to_date': t.to_date.isoformat() if t.to_date else None,
        'purpose': t.purpose, 'mode': t.mode,
        'estimated_amount': float(t.estimated_amount or 0),
        'claim_total': claim_total,
        'status': t.status,
        'approved_by': t.approved_by,
        'created_at': t.created_at.isoformat() if t.created_at else None,
        'claims': [{
            'id': c.id, 'expense_type': c.expense_type, 'amount': float(c.amount or 0),
            'bill_url': c.bill_url, 'status': c.status,
        } for c in claims],
    }


@travel_bp.route('/requests', methods=['GET', 'POST'])
def requests():
    if request.method == 'GET':
        q = TravelRequest.query.filter_by(company_id=g.company_id)
        e = request.args.get('employee_id')
        s = request.args.get('status')
        if e:
            q = q.filter_by(employee_id=e)
        if s:
            q = q.filter_by(status=s)
        q = q.order_by(TravelRequest.created_at.desc()).all()
        return jsonify({'data': [request_to_dict(t) for t in q]}), 200
    d = request.json
    if not d.get('employee_id'):
        return jsonify({'error': 'Employee is required'}), 400
    t = TravelRequest(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=d['employee_id'],
        from_location=d.get('from_location'), to_location=d.get('to_location'),
        from_date=_parse_date(d.get('from_date')), to_date=_parse_date(d.get('to_date')),
        purpose=d.get('purpose'), mode=d.get('mode'),
        estimated_amount=d.get('estimated_amount') or 0,
        status='pending',
    )
    db.session.add(t)
    db.session.flush()
    # Optional: bill-backed allowance line items submitted along with the request
    for c in (d.get('claims') or []):
        if not c.get('amount'):
            continue
        db.session.add(TravelClaim(
            id=str(uuid.uuid4()), travel_request_id=t.id, employee_id=d['employee_id'],
            expense_type=c.get('expense_type', 'travel'), amount=c.get('amount', 0),
            bill_url=c.get('bill_url'), status='pending',
        ))
    db.session.commit()
    return jsonify({'data': request_to_dict(t), 'message': 'Travel allowance claim submitted to HR'}), 201


@travel_bp.route('/requests/<tid>/claims', methods=['POST'])
def add_claim(tid):
    """Employee attaches a bill-backed expense line to a travel request."""
    t = TravelRequest.query.filter_by(id=tid, company_id=g.company_id).first()
    if not t:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    c = TravelClaim(
        id=str(uuid.uuid4()), travel_request_id=tid, employee_id=t.employee_id,
        expense_type=d.get('expense_type', 'travel'), amount=d.get('amount', 0),
        bill_url=d.get('bill_url'), status='pending',
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'data': request_to_dict(t), 'message': 'Bill added to travel claim'}), 201


@travel_bp.route('/requests/<tid>/approve', methods=['POST'])
def approve_travel(tid):
    """HR approves or rejects the travel allowance claim."""
    t = TravelRequest.query.filter_by(id=tid, company_id=g.company_id).first()
    if not t:
        return jsonify({'error': 'Not found'}), 404
    d = request.json or {}
    action = d.get('action') or d.get('status') or 'approved'
    if action not in ('approved', 'rejected'):
        action = 'approved'
    t.status = action
    t.approved_by = d.get('approved_by', 'HR')
    for c in TravelClaim.query.filter_by(travel_request_id=tid).all():
        c.status = action
    db.session.commit()
    return jsonify({'data': request_to_dict(t), 'message': f'Travel claim {action} by HR'}), 200


@travel_bp.route('/requests/<tid>/send-to-accounts', methods=['POST'])
def send_to_accounts(tid):
    """HR forwards an approved claim to the accounts team for payment."""
    t = TravelRequest.query.filter_by(id=tid, company_id=g.company_id).first()
    if not t:
        return jsonify({'error': 'Not found'}), 404
    if t.status not in ('approved', 'sent_to_accounts'):
        return jsonify({'error': 'Only approved claims can be sent to accounts'}), 400
    t.status = 'sent_to_accounts'
    db.session.commit()
    return jsonify({'data': request_to_dict(t), 'message': 'Forwarded to accounts team for payment'}), 200


@travel_bp.route('/requests/<tid>/pay', methods=['POST'])
def mark_paid(tid):
    """Accounts team records the reimbursement payment."""
    t = TravelRequest.query.filter_by(id=tid, company_id=g.company_id).first()
    if not t:
        return jsonify({'error': 'Not found'}), 404
    if t.status not in ('sent_to_accounts', 'approved'):
        return jsonify({'error': 'Claim must be approved/sent to accounts before payment'}), 400
    t.status = 'paid'
    for c in TravelClaim.query.filter_by(travel_request_id=tid).all():
        c.status = 'paid'
    db.session.commit()
    return jsonify({'data': request_to_dict(t), 'message': 'Reimbursement marked as paid'}), 200
