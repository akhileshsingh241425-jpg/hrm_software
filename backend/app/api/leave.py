from flask import Blueprint, request, jsonify, g; from app import db; from app.models import LeaveType, LeaveApplication, LeaveApproval, CompOff, Employee, Holiday; import uuid; from datetime import datetime
leave_bp = Blueprint('leave', __name__)

@leave_bp.route('/types', methods=['GET','POST'])
def types():
    if request.method == 'GET':
        return jsonify({'data':[t.to_dict() for t in LeaveType.query.filter_by(company_id=g.company_id).all()]}),200
    d=request.json; t=LeaveType(id=str(uuid.uuid4()),company_id=g.company_id,name=d['name'],code=d.get('code'),max_days_per_year=d.get('max_days_per_year',12),carry_forward=d.get('carry_forward',False),max_carry_forward=d.get('max_carry_forward',0),requires_approval=d.get('requires_approval',True),approval_levels=d.get('approval_levels',1),is_paid=d.get('is_paid',True),gender_restriction=d.get('gender_restriction'),probation_ineligible=d.get('probation_ineligible',False))
    db.session.add(t); db.session.commit()
    return jsonify({'data':t.to_dict(),'message':'Created'}),201
LeaveType.to_dict = lambda self: {'id':self.id,'name':self.name,'code':self.code,'max_days_per_year':self.max_days_per_year,'max_days':self.max_days_per_year,'carry_forward':self.carry_forward,'requires_approval':self.requires_approval,'approval_levels':self.approval_levels,'is_paid':self.is_paid,'gender_restriction':self.gender_restriction,'description':self.description}

@leave_bp.route('/applications', methods=['GET','POST'])
def applications():
    if request.method == 'GET':
        q=LeaveApplication.query.filter_by(company_id=g.company_id)
        s=request.args.get('status'); e=request.args.get('employee_id')
        if s: q=q.filter_by(status=s)
        if e: q=q.filter_by(employee_id=e)
        q=q.order_by(LeaveApplication.applied_at.desc())
        return jsonify({'data':[a.to_dict() for a in q.all()]}),200
    d=request.json
    from_raw = d.get('from_date') or d.get('start_date')
    to_raw = d.get('to_date') or d.get('end_date')
    if not from_raw or not to_raw:
        return jsonify({'error':'Start and end dates are required'}),400
    if not d.get('employee_id'):
        return jsonify({'error':'Employee is required'}),400
    if not d.get('leave_type_id'):
        return jsonify({'error':'Leave type is required'}),400
    fd=datetime.strptime(from_raw,'%Y-%m-%d').date()
    td=datetime.strptime(to_raw,'%Y-%m-%d').date()
    if td < fd:
        return jsonify({'error':'End date cannot be before start date'}),400
    days=(td-fd).days+1
    lt=LeaveType.query.get(d['leave_type_id'])
    if not lt:
        return jsonify({'error':'Invalid leave type'}),400
    used=LeaveApplication.query.filter(LeaveApplication.employee_id==d['employee_id'],LeaveApplication.leave_type_id==d['leave_type_id'],LeaveApplication.status=='approved',db.extract('year',LeaveApplication.from_date)==fd.year).with_entities(db.func.sum(LeaveApplication.total_days)).scalar() or 0
    if lt.max_days_per_year and used+days>lt.max_days_per_year: return jsonify({'error':f'Balance insufficient. Available: {lt.max_days_per_year-used} days'}),400
    app=LeaveApplication(id=str(uuid.uuid4()),company_id=g.company_id,employee_id=d['employee_id'],leave_type_id=d['leave_type_id'],from_date=fd,to_date=td,total_days=days,reason=d.get('reason'),contact_during_leave=d.get('contact_during_leave'))
    db.session.add(app); db.session.commit()
    return jsonify({'data':app.to_dict(),'message':'Leave applied'}),201

@leave_bp.route('/applications/<aid>/approve', methods=['POST'])
def approve(aid):
    app=LeaveApplication.query.filter_by(id=aid,company_id=g.company_id).first()
    if not app: return jsonify({'error':'Not found'}),404
    d=request.json or {}
    # Accept either {action: 'approved'|'rejected'} or {status: ...}
    new_status = d.get('action') or d.get('status') or 'approved'
    if new_status not in ('approved','rejected'): new_status='approved'
    existing_levels = LeaveApproval.query.filter_by(leave_application_id=aid).count()
    level = d.get('level', existing_levels + 1)
    a=LeaveApproval(id=str(uuid.uuid4()),leave_application_id=aid,approver_id=d.get('approver_id','system'),level=level,status=new_status,comment=d.get('comment'))
    db.session.add(a)
    if new_status=='rejected':
        app.status='rejected'
    else:
        lt=LeaveType.query.get(app.leave_type_id)
        required_levels = lt.approval_levels if lt and lt.approval_levels else 1
        if level>=required_levels:
            app.status='approved'
    db.session.commit()
    return jsonify({'data':app.to_dict(),'message':f'Leave {new_status}'}),200
LeaveApplication.to_dict = lambda self: {'id':self.id,'employee_id':self.employee_id,'employee_name':Employee.query.get(self.employee_id).full_name if Employee.query.get(self.employee_id) else None,'leave_type_id':self.leave_type_id,'leave_type_name':LeaveType.query.get(self.leave_type_id).name if LeaveType.query.get(self.leave_type_id) else None,'from_date':self.from_date.isoformat(),'to_date':self.to_date.isoformat(),'start_date':self.from_date.isoformat(),'end_date':self.to_date.isoformat(),'total_days':self.total_days,'reason':self.reason,'status':self.status,'applied_at':self.applied_at.isoformat()}

@leave_bp.route('/balance/<eid>', methods=['GET'])
def balance(eid):
    types=LeaveType.query.filter_by(company_id=g.company_id).all()
    return jsonify({'data':[{'leave_type_id':t.id,'leave_type':t.name,'code':t.code,'total':t.max_days_per_year,'used':int(LeaveApplication.query.filter(LeaveApplication.employee_id==eid,LeaveApplication.leave_type_id==t.id,LeaveApplication.status=='approved').with_entities(db.func.sum(LeaveApplication.total_days)).scalar() or 0),'available':t.max_days_per_year-int(LeaveApplication.query.filter(LeaveApplication.employee_id==eid,LeaveApplication.leave_type_id==t.id,LeaveApplication.status=='approved').with_entities(db.func.sum(LeaveApplication.total_days)).scalar() or 0)} for t in types]}),200

@leave_bp.route('/holidays', methods=['GET','POST'])
def holidays():
    if request.method == 'GET':
        y=request.args.get('year',datetime.now().year,type=int)
        return jsonify({'data':[{'id':h.id,'name':h.name,'date':h.date.isoformat(),'type':h.type} for h in Holiday.query.filter(db.extract('year',Holiday.date)==y).all()]}),200
    d=request.json; h=Holiday(id=str(uuid.uuid4()),company_id=g.company_id,name=d['name'],date=datetime.strptime(d['date'],'%Y-%m-%d').date(),type=d.get('type','public'))
    db.session.add(h); db.session.commit()
    return jsonify({'data':{'id':h.id,'name':h.name},'message':'Added'}),201
