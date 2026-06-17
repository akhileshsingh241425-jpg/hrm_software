from flask import Blueprint, request, jsonify, g
from app.models import PerformanceReview, PerformanceMetric, Goal, Feedback360, Training, TrainingAttendance, Skill, Employee
from app import db
import uuid
from datetime import datetime

perf_bp = Blueprint('performance', __name__)


def _emp_name(eid):
    e = Employee.query.get(eid) if eid else None
    return e.full_name if e else None


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


@perf_bp.route('/reviews', methods=['GET', 'POST'])
def reviews():
    if request.method == 'GET':
        q = PerformanceReview.query.filter_by(company_id=g.company_id)
        e = request.args.get('employee_id')
        if e:
            q = q.filter_by(employee_id=e)
        return jsonify({'data': [{
            'id': r.id, 'employee_id': r.employee_id,
            'employee_name': _emp_name(r.employee_id),
            'reviewer_id': r.reviewer_id, 'reviewer': r.reviewer_id,
            'review_type': r.review_type,
            'review_date': r.period_end.isoformat() if r.period_end else (r.created_at.date().isoformat() if r.created_at else None),
            'period_start': r.period_start.isoformat() if r.period_start else None,
            'period_end': r.period_end.isoformat() if r.period_end else None,
            'overall_rating': float(r.overall_rating) if r.overall_rating else None,
            'rating': float(r.overall_rating) if r.overall_rating else 0,
            'comments': r.reviewer_comment,
            'status': r.status,
            'submitted_at': r.submitted_at.isoformat() if r.submitted_at else None
        } for r in q.order_by(PerformanceReview.created_at.desc()).all()]}), 200
    d = request.json
    review_date = _parse_date(d.get('review_date'))
    r = PerformanceReview(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=d['employee_id'],
        reviewer_id=d.get('reviewer_id') or d.get('reviewer'),
        review_type=d.get('review_type', 'annual'),
        period_start=_parse_date(d.get('period_start')),
        period_end=_parse_date(d.get('period_end')) or review_date,
        overall_rating=d.get('overall_rating') or d.get('rating'),
        reviewer_comment=d.get('reviewer_comment') or d.get('comments'),
        self_assessment=d.get('self_assessment'),
        status='submitted' if (d.get('rating') or d.get('overall_rating')) else 'draft',
        submitted_at=datetime.utcnow() if (d.get('rating') or d.get('overall_rating')) else None,
    )
    db.session.add(r)
    if d.get('metrics'):
        for m in d['metrics']:
            db.session.add(PerformanceMetric(
                id=str(uuid.uuid4()), review_id=r.id, metric_name=m['metric_name'],
                weightage=m.get('weightage'), score=m.get('score'), target=m.get('target')
            ))
    db.session.commit()
    return jsonify({'data': {
        'id': r.id, 'employee_id': r.employee_id, 'employee_name': _emp_name(r.employee_id),
        'reviewer': r.reviewer_id, 'review_date': r.period_end.isoformat() if r.period_end else None,
        'rating': float(r.overall_rating) if r.overall_rating else 0,
        'comments': r.reviewer_comment, 'status': r.status,
    }, 'message': 'Review created'}), 201


@perf_bp.route('/reviews/<rid>/submit', methods=['POST'])
def submit_review(rid):
    r = PerformanceReview.query.filter_by(id=rid, company_id=g.company_id).first()
    if not r:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    r.overall_rating = d.get('overall_rating') or d.get('rating')
    r.strengths = d.get('strengths')
    r.areas_for_improvement = d.get('areas_for_improvement')
    r.goals_next = d.get('goals_next')
    r.reviewer_comment = d.get('reviewer_comment') or d.get('comments')
    r.status = 'submitted'
    r.submitted_at = datetime.utcnow()
    if d.get('metrics'):
        PerformanceMetric.query.filter_by(review_id=rid).delete()
        for m in d['metrics']:
            db.session.add(PerformanceMetric(
                id=str(uuid.uuid4()), review_id=rid, metric_name=m['metric_name'],
                weightage=m.get('weightage'), score=m.get('score'), target=m.get('target')
            ))
    db.session.commit()
    return jsonify({'message': 'Submitted'}), 200


@perf_bp.route('/goals', methods=['GET', 'POST'])
def goals():
    if request.method == 'GET':
        q = Goal.query
        e = request.args.get('employee_id')
        cat = request.args.get('category')
        if e:
            q = q.filter_by(employee_id=e)
        if cat:
            q = q.filter_by(category=cat)
        return jsonify({'data': [{
            'id': go.id, 'employee_id': go.employee_id,
            'employee_name': _emp_name(go.employee_id),
            'title': go.title, 'description': go.description,
            'goal_type': go.goal_type, 'category': go.category,
            'progress': go.progress, 'status': go.status,
            'start_date': go.start_date.isoformat() if go.start_date else None,
            'end_date': go.end_date.isoformat() if go.end_date else None
        } for go in q.order_by(Goal.created_at.desc()).all()]}), 200
    d = request.json
    go = Goal(
        id=str(uuid.uuid4()), employee_id=d['employee_id'], title=d['title'],
        description=d.get('description'), goal_type=d.get('goal_type', 'quarterly'),
        category=d.get('category', 'okr'),
        start_date=_parse_date(d.get('start_date')),
        end_date=_parse_date(d.get('end_date')),
        status='active'
    )
    db.session.add(go)
    db.session.commit()
    return jsonify({'data': {
        'id': go.id, 'employee_id': go.employee_id, 'employee_name': _emp_name(go.employee_id),
        'title': go.title, 'description': go.description, 'progress': go.progress,
        'status': go.status,
        'start_date': go.start_date.isoformat() if go.start_date else None,
        'end_date': go.end_date.isoformat() if go.end_date else None,
    }, 'message': 'Goal created'}), 201


@perf_bp.route('/goals/<gid>/progress', methods=['PUT'])
def update_progress(gid):
    go = Goal.query.get(gid)
    if not go:
        return jsonify({'error': 'Not found'}), 404
    if 'progress' in request.json:
        go.progress = request.json.get('progress', go.progress)
    if go.progress >= 100:
        go.status = 'completed'
    elif go.progress > 0:
        go.status = 'active'
    db.session.commit()
    return jsonify({'data': {'id': go.id, 'progress': go.progress, 'status': go.status}}), 200


@perf_bp.route('/feedback360', methods=['GET', 'POST'])
def feedback360():
    if request.method == 'GET':
        e = request.args.get('employee_id')
        q = Feedback360.query
        if e:
            q = q.filter_by(employee_id=e)
        return jsonify({'data': [{
            'id': f.id, 'employee_id': f.employee_id,
            'employee_name': _emp_name(f.employee_id),
            'reviewer_id': f.reviewer_id, 'reviewer_email': f.reviewer_id,
            'category': f.review_type,
            'communication': f.communication, 'teamwork': f.teamwork,
            'leadership': f.leadership, 'overall': f.overall,
            'rating': f.overall, 'comments': f.strengths
        } for f in q.order_by(Feedback360.submitted_at.desc()).all()]}), 200
    d = request.json
    rating = d.get('overall') or d.get('rating')
    f = Feedback360(
        id=str(uuid.uuid4()), employee_id=d['employee_id'],
        reviewer_id=d.get('reviewer_id') or d.get('reviewer_email'),
        review_type=d.get('review_type') or d.get('category', 'peer'),
        communication=d.get('communication'),
        teamwork=d.get('teamwork'), leadership=d.get('leadership'),
        reliability=d.get('reliability'), innovation=d.get('innovation'),
        overall=rating, strengths=d.get('strengths') or d.get('comments'),
        improvements=d.get('improvements')
    )
    db.session.add(f)
    db.session.commit()
    return jsonify({'data': {
        'id': f.id, 'employee_id': f.employee_id, 'employee_name': _emp_name(f.employee_id),
        'reviewer_email': f.reviewer_id, 'category': f.review_type,
        'rating': f.overall, 'comments': f.strengths,
    }, 'message': 'Feedback submitted'}), 201


@perf_bp.route('/trainings', methods=['GET', 'POST'])
def trainings():
    if request.method == 'GET':
        return jsonify({'data': [{
            'id': t.id, 'title': t.title, 'name': t.title, 'trainer': t.trainer,
            'description': t.description,
            'start_date': t.start_date.isoformat() if t.start_date else None,
            'end_date': t.end_date.isoformat() if t.end_date else None,
            'duration_hours': t.duration_hours, 'mode': t.mode, 'status': t.status
        } for t in Training.query.filter_by(company_id=g.company_id).order_by(Training.created_at.desc()).all()]}), 200
    d = request.json
    t = Training(
        id=str(uuid.uuid4()), company_id=g.company_id,
        title=d.get('title') or d.get('name'),
        description=d.get('description'), trainer=d.get('trainer'),
        start_date=_parse_date(d.get('start_date')),
        end_date=_parse_date(d.get('end_date')),
        duration_hours=d.get('duration_hours'), mode=d.get('mode', 'classroom'),
        status='planned'
    )
    db.session.add(t)
    db.session.commit()
    return jsonify({'data': {
        'id': t.id, 'title': t.title, 'name': t.title, 'trainer': t.trainer,
        'description': t.description,
        'start_date': t.start_date.isoformat() if t.start_date else None,
        'end_date': t.end_date.isoformat() if t.end_date else None,
        'status': t.status,
    }, 'message': 'Training created'}), 201
