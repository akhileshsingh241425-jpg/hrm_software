from flask import Blueprint, request, jsonify, g
from app import db
from app.models import (
    Employee, Attendance, PerformanceReview, Goal, Feedback360,
    Skill, Training, TrainingAttendance, DisciplinaryCase, ExpenseClaim,
    TravelRequest, LeaveApplication, JobPosting, JobApplication, EmployeeExit
)
from app.ai import (
    resume_parser, attrition_predictor, sentiment_analyzer,
    skills_analyzer, anomaly_detector, engagement_scorer,
    performance_predictor, chatbot
)
from datetime import date, datetime, timedelta
from collections import defaultdict
import uuid

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/health', methods=['GET'])
def ai_health():
    return jsonify({'status': 'ok', 'module': 'ai', 'endpoints': [
        'resume/parse', 'candidates/match', 'attrition/predict',
        'sentiment/analyze', 'skills/gap', 'expenses/anomalies',
        'attendance/anomalies', 'engagement/score', 'performance/predict',
        'chatbot/ask', 'dashboard'
    ]})

@ai_bp.route('/resume/parse', methods=['POST'])
def parse_resume():
    data = request.json
    text = data.get('text', '')
    if not text:
        return jsonify({'error': 'No resume text provided'}), 400
    result = resume_parser.parse_resume(text)
    return jsonify({'data': result}), 200

@ai_bp.route('/candidates/match', methods=['POST'])
def match_candidates():
    data = request.json
    job_id = data.get('job_posting_id')
    job = JobPosting.query.filter_by(id=job_id, company_id=g.company_id).first()
    if not job:
        return jsonify({'error': 'Job posting not found'}), 404
    requirements = f"{job.title} {job.description or ''} {job.requirements or ''}"
    applications = JobApplication.query.filter_by(
        job_posting_id=job_id, company_id=g.company_id
    ).all()
    candidates = [{
        'id': a.id, 'name': a.applicant_name,
        'resume_text': f"{a.applicant_name} {a.qualification or ''} {a.resume_url or ''} experience {a.experience_years or 0} years skills"
    } for a in applications]
    results = resume_parser.match_candidates(requirements, candidates)
    return jsonify({'data': results, 'job_title': job.title}), 200

def _gather_employee_stats(employee):
    attendance = Attendance.query.filter_by(
        employee_id=employee.id, company_id=g.company_id
    ).all()
    att_stats = defaultdict(int)
    for a in attendance:
        att_stats['total'] += 1
        if a.status:
            att_stats[a.status] += 1

    perf = PerformanceReview.query.filter_by(
        employee_id=employee.id, company_id=g.company_id
    ).all()
    goals = Goal.query.filter_by(employee_id=employee.id).all()
    feedback = Feedback360.query.filter_by(employee_id=employee.id).all()
    skills = Skill.query.filter_by(employee_id=employee.id).all()
    disciplinary = DisciplinaryCase.query.filter_by(
        employee_id=employee.id, company_id=g.company_id
    ).all()
    leaves = LeaveApplication.query.filter_by(
        employee_id=employee.id, company_id=g.company_id,
        status='approved'
    ).all()
    total_leave_days = sum(l.total_days or 0 for l in leaves)
    expenses = ExpenseClaim.query.filter_by(
        employee_id=employee.id, company_id=g.company_id
    ).all()
    travels = TravelRequest.query.filter_by(
        employee_id=employee.id, company_id=g.company_id
    ).all()
    trainings_attended = db.session.query(TrainingAttendance).join(
        Training, TrainingAttendance.training_id == Training.id
    ).filter(
        TrainingAttendance.employee_id == employee.id,
        Training.company_id == g.company_id,
        TrainingAttendance.attended == True
    ).count()

    return {
        'attendance': dict(att_stats),
        'performance': perf,
        'goals': goals,
        'feedback_360': feedback,
        'skills': skills,
        'disciplinary': disciplinary,
        'total_leave_taken': total_leave_days,
        'leave_utilization': min(total_leave_days / 30.0, 1.0),
        'expense_count': len(expenses),
        'expenses': expenses,
        'travel_count': len(travels),
        'trainings_completed': trainings_attended,
        'promotions': 0,
        'salary_growth': 5.0,
    }

@ai_bp.route('/attrition/predict', methods=['GET'])
def predict_attrition():
    eid = request.args.get('employee_id')
    if eid:
        emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
        if not emp:
            return jsonify({'error': 'Employee not found'}), 404
        stats = _gather_employee_stats(emp)
        result = attrition_predictor.predict(emp, stats)
        return jsonify({'data': result}), 200

    employees = Employee.query.filter_by(company_id=g.company_id, status='active').all()
    results = []
    for emp in employees:
        stats = _gather_employee_stats(emp)
        pred = attrition_predictor.predict(emp, stats)
        pred['employee_id'] = emp.id
        pred['employee_name'] = emp.full_name
        pred['department'] = emp.department.name if emp.department else None
        pred['job_title'] = emp.job_title
        results.append(pred)
    results.sort(key=lambda x: x['risk_score'], reverse=True)
    high_risk = sum(1 for r in results if r['risk_level'] == 'high')
    medium_risk = sum(1 for r in results if r['risk_level'] == 'medium')
    return jsonify({
        'data': results,
        'summary': {
            'total': len(results),
            'high_risk': high_risk,
            'medium_risk': medium_risk,
            'low_risk': len(results) - high_risk - medium_risk,
        }
    }), 200

@ai_bp.route('/sentiment/analyze', methods=['POST'])
def analyze_sentiment():
    data = request.json
    text = data.get('text', '')
    if data.get('batch'):
        result = sentiment_analyzer.analyze_batch(data['batch'])
    elif data.get('feedback_list'):
        result = sentiment_analyzer.analyze_feedback(data['feedback_list'])
    else:
        result = sentiment_analyzer.analyze(text)
    return jsonify({'data': result}), 200

@ai_bp.route('/skills/gap/<eid>', methods=['GET'])
def skills_gap(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404
    skills = Skill.query.filter_by(employee_id=eid).all()
    stats = _gather_employee_stats(emp)
    result = skills_analyzer.analyze_employee(emp, skills, stats)
    return jsonify({'data': result}), 200

@ai_bp.route('/skills/gap', methods=['GET'])
def skills_gap_all():
    employees = Employee.query.filter_by(company_id=g.company_id).all()
    results = []
    for emp in employees:
        skills = Skill.query.filter_by(employee_id=emp.id).all()
        stats = _gather_employee_stats(emp)
        gap = skills_analyzer.analyze_employee(emp, skills, stats)
        results.append(gap)
    needs_training = sum(1 for r in results if r.get('readiness') == 'needs_training')
    return jsonify({
        'data': results,
        'summary': {
            'total': len(results),
            'needs_training': needs_training,
            'moderate': sum(1 for r in results if r.get('readiness') == 'moderate'),
            'ready': sum(1 for r in results if r.get('readiness') == 'ready'),
        }
    }), 200

@ai_bp.route('/expenses/anomalies', methods=['GET'])
def expense_anomalies():
    claims = ExpenseClaim.query.filter_by(company_id=g.company_id).all()
    if not claims:
        return jsonify({'data': [], 'summary': {'total': 0, 'anomalies': 0}}), 200
    results = anomaly_detector.detect_expense_anomalies(claims)
    anomalies = sum(1 for r in results if r['is_anomaly'])
    return jsonify({
        'data': results,
        'summary': {'total': len(results), 'anomalies': anomalies, 'normal': len(results) - anomalies}
    }), 200

@ai_bp.route('/attendance/anomalies', methods=['GET'])
def attendance_anomalies():
    days = int(request.args.get('days', 30))
    since = date.today() - timedelta(days=days)
    records = Attendance.query.filter(
        Attendance.company_id == g.company_id,
        Attendance.date >= since
    ).all()
    results = anomaly_detector.detect_attendance_anomalies(records)
    return jsonify({'data': results, 'period_days': days}), 200

@ai_bp.route('/engagement/score/<eid>', methods=['GET'])
def engagement_score(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404
    stats = _gather_employee_stats(emp)
    result = engagement_scorer.score(emp, stats)
    return jsonify({'data': result}), 200

@ai_bp.route('/engagement/scores', methods=['GET'])
def engagement_scores_all():
    did = request.args.get('department_id')
    q = Employee.query.filter_by(company_id=g.company_id, status='active')
    if did:
        q = q.filter_by(department_id=did)
    employees = q.all()
    pairs = [(emp, _gather_employee_stats(emp)) for emp in employees]
    result = engagement_scorer.team_score(pairs)
    return jsonify({'data': result}), 200

@ai_bp.route('/performance/predict', methods=['GET'])
def predict_performance():
    eid = request.args.get('employee_id')
    if eid:
        emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
        if not emp:
            return jsonify({'error': 'Employee not found'}), 404
        stats = _gather_employee_stats(emp)
        result = performance_predictor.predict(emp, stats)
        return jsonify({'data': result}), 200

    employees = Employee.query.filter_by(company_id=g.company_id, status='active').all()
    results = []
    for emp in employees:
        stats = _gather_employee_stats(emp)
        pred = performance_predictor.predict(emp, stats)
        pred['employee_id'] = emp.id
        pred['employee_name'] = emp.full_name
        pred['department'] = emp.department.name if emp.department else None
        results.append(pred)
    results.sort(key=lambda x: x['predicted_rating'], reverse=True)
    return jsonify({'data': results}), 200

@ai_bp.route('/chatbot/ask', methods=['POST'])
def chatbot_ask():
    data = request.json
    query = data.get('query', '')
    if not query:
        return jsonify({'error': 'No query provided'}), 400
    result = chatbot.ask(query)
    return jsonify({'data': result}), 200

@ai_bp.route('/dashboard', methods=['GET'])
def ai_dashboard():
    employees = Employee.query.filter_by(company_id=g.company_id).all()
    active_employees = [e for e in employees if e.status == 'active']

    pairs = [(emp, _gather_employee_stats(emp)) for emp in active_employees]

    attrition_results = []
    for emp, stats in pairs:
        pred = attrition_predictor.predict(emp, stats)
        pred['employee_id'] = emp.id
        pred['employee_name'] = emp.full_name
        attrition_results.append(pred)
    attrition_results.sort(key=lambda x: x['risk_score'], reverse=True)

    engagement_pairs = [(emp, stats) for emp, stats in pairs]
    engagement = engagement_scorer.team_score(engagement_pairs)

    perf_results = []
    for emp, stats in pairs:
        pred = performance_predictor.predict(emp, stats)
        pred['employee_id'] = emp.id
        pred['employee_name'] = emp.full_name
        perf_results.append(pred)
    perf_results.sort(key=lambda x: x['predicted_rating'], reverse=True)

    skills_results = []
    for emp, stats in pairs:
        emp_skills = Skill.query.filter_by(employee_id=emp.id).all()
        gap = skills_analyzer.analyze_employee(emp, emp_skills, stats)
        skills_results.append(gap)

    claims = ExpenseClaim.query.filter_by(company_id=g.company_id).all()
    expense_anomalies = anomaly_detector.detect_expense_anomalies(claims) if claims else []

    feedback_texts = []
    for r in PerformanceReview.query.filter_by(company_id=g.company_id).all():
        if r.strengths: feedback_texts.append(r.strengths)
        if r.areas_for_improvement: feedback_texts.append(r.areas_for_improvement)
        if r.reviewer_comment: feedback_texts.append(r.reviewer_comment)
    sentiment = sentiment_analyzer.analyze_feedback(feedback_texts)

    return jsonify({
        'data': {
            'attrition': {
                'predictions': attrition_results[:10],
                'summary': {
                    'high_risk': sum(1 for r in attrition_results if r['risk_level'] == 'high'),
                    'medium_risk': sum(1 for r in attrition_results if r['risk_level'] == 'medium'),
                    'total': len(attrition_results),
                }
            },
            'engagement': engagement,
            'performance': {
                'top_performers': perf_results[:5],
                'average_rating': round(
                    sum(r['predicted_rating'] for r in perf_results) / max(len(perf_results), 1), 2
                ),
            },
            'skills_gap': {
                'needs_training': sum(1 for r in skills_results if r.get('readiness') == 'needs_training'),
                'ready': sum(1 for r in skills_results if r.get('readiness') == 'ready'),
                'total': len(skills_results),
            },
            'anomalies': {
                'expense': len([r for r in expense_anomalies if r['is_anomaly']]),
                'total_expense': len(expense_anomalies),
            },
            'sentiment': {
                'overall': sentiment.get('overall_sentiment', 'neutral'),
                'positive_pct': round(sentiment.get('average_positive', 0) * 100, 1),
                'negative_pct': round(sentiment.get('average_negative', 0) * 100, 1),
            },
        }
    }), 200
