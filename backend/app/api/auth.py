import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    verify_jwt_in_request, get_jwt_identity,
)
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User, Company, Role, Employee, user_roles

auth_bp = Blueprint('auth', __name__)

ADMIN_SLUGS = {'admin', 'super_admin', 'hr', 'hr_admin', 'hr_manager', 'owner'}


def get_user_role(user):
    """Return 'admin' or 'employee' for a user based on assigned roles."""
    slugs = [s for (s,) in db.session.query(Role.slug)
             .join(user_roles, Role.id == user_roles.c.role_id)
             .filter(user_roles.c.user_id == user.id).all()]
    if any(s and s.lower() in ADMIN_SLUGS for s in slugs):
        return 'admin'
    if slugs:
        return 'employee'
    # No roles assigned — infer:
    # 1. Users with no linked employee record are treated as admins.
    if not user.employee_id:
        return 'admin'
    # 2. Employees whose code marks them as admin/HR staff.
    emp = Employee.query.get(user.employee_id)
    if emp and emp.employee_code and emp.employee_code.upper().startswith('ADM'):
        return 'admin'
    # 3. A known admin email pattern.
    if user.email and user.email.split('@')[0] in ('admin', 'hr', 'hradmin'):
        return 'admin'
    return 'employee'


def user_payload(user, company):
    emp = Employee.query.get(user.employee_id) if user.employee_id else None
    return {
        'id': user.id,
        'email': user.email,
        'phone': user.phone,
        'role': get_user_role(user),
        'employee_id': user.employee_id,
        'employee_name': emp.full_name if emp else None,
        'employee_code': emp.employee_code if emp else None,
        'department': emp.department.name if emp and emp.department else None,
        'job_title': emp.job_title if emp else None,
        'photo_url': emp.photo_url if emp else None,
        'company_id': company.id if company else user.company_id,
        'company_code': company.code if company else None,
        'company_name': company.name if company else None,
    }


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    if not data:
        return jsonify({'error': 'Data required'}), 400
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    company_code = data.get('company_code', '')
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    company = Company.query.filter_by(code=company_code).first() if company_code else Company.query.first()
    if not company:
        return jsonify({'error': 'Invalid company code'}), 404
    user = User.query.filter_by(email=email, company_id=company.id).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Invalid credentials'}), 401
    if not user.is_active:
        return jsonify({'error': 'Account deactivated'}), 403
    user.last_login = datetime.utcnow()
    db.session.commit()
    payload = user_payload(user, company)
    token = create_access_token(identity=user.id, additional_claims={
        'company_id': company.id, 'company_code': company.code, 'role': payload['role'],
    })
    refresh = create_refresh_token(identity=user.id)
    return jsonify({
        'access_token': token, 'refresh_token': refresh,
        'user': payload,
        'company': {'id': company.id, 'name': company.name, 'code': company.code},
    }), 200


@auth_bp.route('/me', methods=['GET'])
def me():
    # Validate the JWT if present; otherwise fall back to the company's first
    # user so the dev "skip" token keeps working during local development.
    user = None
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
        if uid:
            user = User.query.get(uid)
    except Exception:
        user = None
    if not user:
        cid = request.headers.get('X-Company-Id', '')
        company = Company.query.filter((Company.id == cid) | (Company.code == cid)).first() if cid else Company.query.first()
        user = User.query.filter_by(company_id=company.id).first() if company else User.query.first()
    if not user:
        return jsonify({'error': 'Not found'}), 404
    company = Company.query.get(user.company_id)
    return jsonify({'data': user_payload(user, company)}), 200
