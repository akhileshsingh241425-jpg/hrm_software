from flask import Blueprint, request, jsonify, g; from app import db; from app.models import Department, Designation; import uuid
dept_bp = Blueprint('departments', __name__)


@dept_bp.route('', methods=['GET','POST'])
def depts():
    if request.method == 'GET':
        depts = Department.query.filter_by(company_id=g.company_id).all()
        return jsonify({'data': [{'id':d.id,'name':d.name,'code':d.code,'head_id':d.head_id,'parent_id':d.parent_id,'description':d.description,'budget':float(d.budget or 0),'status':d.status,'employee_count':Employee.query.filter_by(department_id=d.id,status='active').count()} for d in depts]}), 200
    d = request.json; dept = Department(id=str(uuid.uuid4()), company_id=g.company_id, name=d['name'], code=d.get('code'), description=d.get('description'), parent_id=d.get('parent_id'), budget=d.get('budget',0))
    db.session.add(dept); db.session.commit()
    return jsonify({'data': {'id':dept.id,'name':dept.name}, 'message': 'Created'}), 201

@dept_bp.route('/<did>', methods=['PUT','DELETE'])
def dept_detail(did):
    dept = Department.query.filter_by(id=did, company_id=g.company_id).first()
    if not dept: return jsonify({'error':'Not found'}),404
    if request.method == 'PUT':
        for f in ['name','code','description','head_id','parent_id','budget','status']:
            if f in request.json: setattr(dept, f, request.json[f])
        db.session.commit()
        return jsonify({'message':'Updated'}),200
    dept.status='inactive'; db.session.commit()
    return jsonify({'message':'Deactivated'}),200

# Designations
@dept_bp.route('/designations', methods=['GET','POST'])
def designations():
    if request.method == 'GET':
        return jsonify({'data':[{'id':d.id,'title':d.title,'grade':d.grade,'description':d.description,'min_salary':float(d.min_salary or 0),'max_salary':float(d.max_salary or 0)} for d in Designation.query.filter_by(company_id=g.company_id).all()]}),200
    d = request.json; des = Designation(id=str(uuid.uuid4()), company_id=g.company_id, title=d['title'], grade=d.get('grade'), description=d.get('description'), min_salary=d.get('min_salary'), max_salary=d.get('max_salary'))
    db.session.add(des); db.session.commit()
    return jsonify({'data':{'id':des.id,'title':des.title,'grade':des.grade,'description':des.description},'message':'Created'}),201

from app.models import Employee
