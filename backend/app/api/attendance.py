from flask import Blueprint, request, jsonify, g; from app import db; from app.models import Attendance, AttendanceRegularization, Shift, Employee; import uuid; from datetime import datetime, date
att_bp = Blueprint('attendance', __name__)

def _parse_dt(value, att_date):
    """Accept either a full ISO datetime or a plain HH:MM time and bind it to att_date."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        pass
    for fmt in ('%H:%M', '%H:%M:%S'):
        try:
            t = datetime.strptime(value, fmt).time()
            return datetime.combine(att_date, t)
        except (ValueError, TypeError):
            continue
    return None

@att_bp.route('/mark', methods=['POST'])
def mark():
    d = request.json; records = d.get('records', [d]); created = []
    for r in records:
        if not r.get('employee_id'):
            continue
        att_date = datetime.strptime(r.get('date') or date.today().isoformat(), '%Y-%m-%d').date()
        existing = Attendance.query.filter_by(employee_id=r['employee_id'], date=att_date).first()
        if existing:
            existing.status = r.get('status', existing.status)
            if r.get('check_in'): existing.check_in = _parse_dt(r['check_in'], att_date)
            if r.get('check_out'): existing.check_out = _parse_dt(r['check_out'], att_date)
            existing.remarks = r.get('remarks'); created.append(existing)
        else:
            a = Attendance(id=str(uuid.uuid4()), company_id=g.company_id, employee_id=r['employee_id'], date=att_date,
                status=r.get('status', 'present'), check_in=_parse_dt(r.get('check_in'), att_date),
                check_out=_parse_dt(r.get('check_out'), att_date),
                shift_id=r.get('shift_id'), marked_via=r.get('marked_via', 'manual'), remarks=r.get('remarks'))
            db.session.add(a); created.append(a)
    db.session.commit()
    return jsonify({'data': [{'id':c.id,'employee_id':c.employee_id,'employee_name':Employee.query.get(c.employee_id).full_name if Employee.query.get(c.employee_id) else None,'date':c.date.isoformat(),'check_in':c.check_in.isoformat() if c.check_in else None,'check_out':c.check_out.isoformat() if c.check_out else None,'status':c.status} for c in created], 'message': f'{len(created)} records saved'}), 200

@att_bp.route('', methods=['GET'])
def list():
    q = Attendance.query.filter_by(company_id=g.company_id)
    d = request.args.get('date'); e = request.args.get('employee_id'); s = request.args.get('status')
    if d: q = q.filter_by(date=datetime.strptime(d, '%Y-%m-%d').date())
    if e: q = q.filter_by(employee_id=e)
    if s: q = q.filter_by(status=s)
    q = q.order_by(Attendance.date.desc())
    return jsonify({'data': [{'id':a.id,'employee_id':a.employee_id,'employee_name':Employee.query.get(a.employee_id).full_name if Employee.query.get(a.employee_id) else None,'date':a.date.isoformat(),'check_in':a.check_in.strftime('%H:%M') if a.check_in else None,'check_out':a.check_out.strftime('%H:%M') if a.check_out else None,'status':a.status,'late_minutes':a.late_minutes,'remarks':a.remarks} for a in q.all()]}), 200

@att_bp.route('/dashboard', methods=['GET'])
def dashboard():
    today = date.today(); records = Attendance.query.filter_by(company_id=g.company_id, date=today).all()
    total = Employee.query.filter_by(company_id=g.company_id, status='active').count()
    present = sum(1 for r in records if r.status == 'present'); absent = sum(1 for r in records if r.status == 'absent')
    late = sum(1 for r in records if r.status == 'late'); on_leave = sum(1 for r in records if r.status == 'leave')
    not_marked = total - len(records)
    return jsonify({'data': {'date': today.isoformat(), 'total': total, 'present': present, 'absent': absent, 'late': late, 'on_leave': on_leave, 'not_marked': not_marked, 'percentage': round(present/total*100, 1) if total else 0}}), 200

@att_bp.route('/shifts', methods=['GET','POST'])
def shifts():
    if request.method == 'GET': return jsonify({'data': [{'id':s.id,'name':s.name,'start_time':s.start_time.strftime('%H:%M') if s.start_time else None,'end_time':s.end_time.strftime('%H:%M') if s.end_time else None,'late_threshold':s.late_threshold_minutes,'grace_period':s.late_threshold_minutes,'is_night':s.is_night_shift} for s in Shift.query.filter_by(company_id=g.company_id).all()]}), 200
    d = request.json; s = Shift(id=str(uuid.uuid4()), company_id=g.company_id, name=d['name'],
        start_time=datetime.strptime(d['start_time'],'%H:%M').time(), end_time=datetime.strptime(d['end_time'],'%H:%M').time(),
        late_threshold_minutes=d.get('grace_period', d.get('late_threshold', 15)), is_night_shift=d.get('is_night', False))
    db.session.add(s); db.session.commit()
    return jsonify({'data': {'id':s.id,'name':s.name,'start_time':s.start_time.strftime('%H:%M'),'end_time':s.end_time.strftime('%H:%M'),'grace_period':s.late_threshold_minutes}, 'message':'Created'}), 201

@att_bp.route('/regularize', methods=['POST'])
def regularize():
    d = request.json; reg = AttendanceRegularization(id=str(uuid.uuid4()), employee_id=d['employee_id'], attendance_id=d.get('attendance_id'),
        date=datetime.strptime(d['date'],'%Y-%m-%d').date(), reason=d['reason'],
        expected_check_in=datetime.fromisoformat(d['expected_check_in']) if d.get('expected_check_in') else None,
        expected_check_out=datetime.fromisoformat(d['expected_check_out']) if d.get('expected_check_out') else None)
    db.session.add(reg); db.session.commit()
    return jsonify({'data': {'id':reg.id}, 'message':'Request submitted'}), 201

@att_bp.route('/report', methods=['GET'])
def report():
    e = request.args.get('employee_id'); m = int(request.args.get('month', date.today().month)); y = int(request.args.get('year', date.today().year))
    q = Attendance.query.filter(db.extract('month',Attendance.date)==m, db.extract('year',Attendance.date)==y)
    if e: q = q.filter_by(employee_id=e)
    all_records = q.all(); total = len(all_records)
    present = sum(1 for r in all_records if r.status=='present')
    absent = sum(1 for r in all_records if r.status=='absent')
    late = sum(1 for r in all_records if r.status=='late')
    return jsonify({'data': {'month':m,'year':y,'total':total,'present':present,'absent':absent,'late':late,'percentage':round(present/total*100,1) if total else 0}}), 200
