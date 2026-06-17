from flask import Blueprint, request, jsonify, g
from app import db
from app.models import DisciplinaryCase, WarningLetter, ShowCause, Employee
import uuid
from datetime import datetime

discipline_bp = Blueprint('discipline', __name__)

@discipline_bp.route('', methods=['GET', 'POST'])
def cases():
    if request.method == 'GET':
        q = DisciplinaryCase.query.filter_by(company_id=g.company_id)
        e = request.args.get('employee_id')
        s = request.args.get('status')
        if e:
            q = q.filter_by(employee_id=e)
        if s:
            q = q.filter_by(status=s)
        q = q.order_by(DisciplinaryCase.created_at.desc()).all()
        return jsonify({'data': [{
            'id': c.id, 'employee_id': c.employee_id,
            'employee_name': Employee.query.get(c.employee_id).full_name if Employee.query.get(c.employee_id) else None,
            'case_type': c.case_type, 'title': c.title, 'severity': c.severity,
            'status': c.status, 'issued_date': c.issued_date.isoformat() if c.issued_date else None
        } for c in q]}), 200
    d = request.json
    c = DisciplinaryCase(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=d['employee_id'],
        case_type=d.get('case_type'), title=d['title'], description=d.get('description'),
        severity=d.get('severity', 'verbal_warning'), issued_by=d.get('issued_by'),
        issued_date=datetime.strptime(d['issued_date'], '%Y-%m-%d').date() if d.get('issued_date') else None
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'data': {'id': c.id}, 'message': 'Case opened'}), 201

@discipline_bp.route('/<cid>/close', methods=['POST'])
def close_case(cid):
    c = DisciplinaryCase.query.filter_by(id=cid, company_id=g.company_id).first()
    if not c:
        return jsonify({'error': 'Not found'}), 404
    c.status = 'closed'
    c.closed_date = datetime.utcnow().date()
    c.outcome = request.json.get('outcome')
    db.session.commit()
    return jsonify({'message': 'Case closed'}), 200

@discipline_bp.route('/warning', methods=['POST'])
def issue_warning():
    d = request.json
    w = WarningLetter(
        id=str(uuid.uuid4()), disciplinary_case_id=d.get('disciplinary_case_id'),
        employee_id=d['employee_id'], letter_type=d['letter_type'], content=d['content'],
        issued_by=d.get('issued_by'),
        issued_date=datetime.strptime(d['issued_date'], '%Y-%m-%d').date() if d.get('issued_date') else None
    )
    db.session.add(w)
    db.session.commit()
    return jsonify({'data': {'id': w.id}, 'message': 'Warning issued'}), 201
