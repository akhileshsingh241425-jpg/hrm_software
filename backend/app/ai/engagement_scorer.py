import numpy as np
from datetime import date, timedelta

class EngagementScorer:
    def __init__(self):
        self.weights = {
            'attendance': 0.20, 'performance': 0.25, 'goals': 0.15,
            'feedback_360': 0.10, 'training': 0.10, 'tenure': 0.05,
            'disciplinary': 0.10, 'leave_utilization': 0.05,
        }

    def score(self, employee, db_stats):
        def safe_div(a, b):
            return a / b if b else 0

        att = db_stats.get('attendance', {})
        total_att = att.get('total', 0)
        present = att.get('present', 0)
        attendance_score = safe_div(present, max(total_att, 1))

        perf = db_stats.get('performance', [])
        if perf:
            ratings = [float(p.overall_rating) for p in perf if p.overall_rating]
            perf_score = np.mean(ratings) / 5.0 if ratings else 0.5
        else:
            perf_score = 0.5

        goals = db_stats.get('goals', [])
        goals_score = safe_div(sum(1 for g in goals if g.status == 'completed'), max(len(goals), 1))

        feedback = db_stats.get('feedback_360', [])
        if feedback:
            overalls = [f.overall for f in feedback if f.overall]
            feedback_score = np.mean(overalls) / 5.0 if overalls else 0.5
        else:
            feedback_score = 0.5

        training = db_stats.get('trainings_completed', 0)
        training_score = min(training / 5.0, 1.0)

        service_years = employee.service_years or 0
        tenure_score = min(service_years / 10.0, 1.0)

        disc = db_stats.get('disciplinary', [])
        disc_score = max(1 - len(disc) * 0.2, 0)

        leave_util = db_stats.get('leave_utilization', 0.3)
        leave_score = max(1 - leave_util, 0)

        components = {
            'attendance': round(attendance_score, 3),
            'performance': round(perf_score, 3),
            'goals': round(goals_score, 3),
            'feedback_360': round(feedback_score, 3),
            'training': round(training_score, 3),
            'tenure': round(tenure_score, 3),
            'disciplinary': round(disc_score, 3),
            'leave_utilization': round(leave_score, 3),
        }

        total = sum(components[k] * self.weights[k] for k in self.weights)
        weighted_score = round(total * 100, 1)

        level = 'highly_engaged' if weighted_score >= 80 else 'engaged' if weighted_score >= 60 else \
                'neutral' if weighted_score >= 40 else 'disengaged' if weighted_score >= 20 else 'at_risk'

        recommendations = []
        if components['attendance'] < 0.6:
            recommendations.append('Address attendance concerns with flexible scheduling')
        if components['performance'] < 0.5:
            recommendations.append('Provide performance improvement plan and mentorship')
        if components['goals'] < 0.4:
            recommendations.append('Set clearer OKRs and regular check-ins')
        if components['training'] < 0.2:
            recommendations.append('Encourage skill development through training programs')
        if components['feedback_360'] < 0.5:
            recommendations.append('Facilitate team-building and peer recognition')
        if components['disciplinary'] < 0.6:
            recommendations.append('Schedule skip-level meetings to address concerns')
        if not recommendations:
            recommendations.append('Maintain current engagement strategies')

        return {
            'employee_id': employee.id,
            'employee_name': employee.full_name,
            'engagement_score': weighted_score,
            'engagement_level': level,
            'components': components,
            'recommendations': recommendations,
        }

    def team_score(self, employees_with_stats):
        if not employees_with_stats:
            return {'team_engagement': 0, 'member_count': 0, 'distribution': {}}
        scores = [self.score(emp, stats) for emp, stats in employees_with_stats]
        avg = np.mean([s['engagement_score'] for s in scores])
        dist = {'highly_engaged': 0, 'engaged': 0, 'neutral': 0, 'disengaged': 0, 'at_risk': 0}
        for s in scores:
            level = s['engagement_level']
            if level in dist:
                dist[level] += 1
        return {
            'team_engagement': round(float(avg), 1),
            'member_count': len(scores),
            'distribution': dist,
            'members': scores,
        }
