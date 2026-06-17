from flask import Blueprint, request, jsonify, g
from app import db
from app.models import ExpenseCategory, ExpenseClaim, Employee
import uuid
from datetime import datetime

expense_bp = Blueprint('expenses', __name__)

@expense_bp.route('/categories', methods=['GET', 'POST'])
def categories():
    if request.method == 'GET':
        return jsonify({'data': [{
            'id': c.id, 'name': c.name, 'code': c.code,
            'max_amount': float(c.max_amount) if c.max_amount else None
        } for c in ExpenseCategory.query.filter_by(company_id=g.company_id).all()]}), 200
    d = request.json
    c = ExpenseCategory(
        id=str(uuid.uuid4()), company_id=g.company_id, name=d['name'],
        code=d.get('code'), max_amount=d.get('max_amount')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'data': {'id': c.id, 'name': c.name, 'code': c.code, 'max_amount': float(c.max_amount) if c.max_amount else None}, 'message': 'Created'}), 201

@expense_bp.route('/claims', methods=['GET', 'POST'])
def claims():
    if request.method == 'GET':
        q = ExpenseClaim.query.filter_by(company_id=g.company_id)
        e = request.args.get('employee_id')
        s = request.args.get('status')
        if e:
            q = q.filter_by(employee_id=e)
        if s:
            q = q.filter_by(status=s)
        q = q.order_by(ExpenseClaim.created_at.desc()).all()
        cat_map = {c.id: c.name for c in ExpenseCategory.query.filter_by(company_id=g.company_id).all()}
        return jsonify({'data': [{
            'id': c.id, 'employee_id': c.employee_id,
            'employee_name': Employee.query.get(c.employee_id).full_name if Employee.query.get(c.employee_id) else None,
            'category_id': c.category_id, 'category_name': cat_map.get(c.category_id),
            'amount': float(c.amount), 'expense_date': c.expense_date.isoformat() if c.expense_date else None,
            'description': c.description, 'status': c.status,
            'reimbursed': c.reimbursed, 'created_at': c.created_at.isoformat()
        } for c in q]}), 200
    d = request.json
    c = ExpenseClaim(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=d['employee_id'],
        category_id=d.get('category_id'), amount=d['amount'],
        expense_date=datetime.strptime(d['expense_date'], '%Y-%m-%d').date() if d.get('expense_date') else None,
        description=d.get('description'), bill_url=d.get('bill_url')
    )
    db.session.add(c)
    db.session.commit()
    cat = ExpenseCategory.query.get(c.category_id) if c.category_id else None
    emp = Employee.query.get(c.employee_id)
    return jsonify({'data': {
        'id': c.id, 'employee_id': c.employee_id,
        'employee_name': emp.full_name if emp else None,
        'category_id': c.category_id, 'category_name': cat.name if cat else None,
        'amount': float(c.amount), 'expense_date': c.expense_date.isoformat() if c.expense_date else None,
        'description': c.description, 'status': c.status, 'reimbursed': c.reimbursed,
        'created_at': c.created_at.isoformat() if c.created_at else None,
    }, 'message': 'Claim submitted'}), 201

@expense_bp.route('/claims/<cid>/approve', methods=['POST'])
def approve_claim(cid):
    c = ExpenseClaim.query.filter_by(id=cid, company_id=g.company_id).first()
    if not c:
        return jsonify({'error': 'Not found'}), 404
    c.status = request.json.get('status', 'approved')
    c.approved_by = request.json.get('approved_by')
    c.approved_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Claim approved'}), 200

@expense_bp.route('/claims/<cid>/reimburse', methods=['POST'])
def reimburse(cid):
    c = ExpenseClaim.query.filter_by(id=cid, company_id=g.company_id).first()
    if not c:
        return jsonify({'error': 'Not found'}), 404
    c.reimbursed = True
    c.reimbursed_at = datetime.utcnow()
    c.status = 'reimbursed'
    db.session.commit()
    return jsonify({'message': 'Reimbursed'}), 200
