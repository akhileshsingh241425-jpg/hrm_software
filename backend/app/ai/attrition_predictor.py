import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from datetime import date, datetime

class AttritionPredictor:
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100, max_depth=8, random_state=42, class_weight='balanced'
        )
        self.scaler = StandardScaler()
        self._trained = False
        self._feature_names = [
            'age', 'service_years', 'years_of_experience', 'attendance_rate',
            'avg_performance_rating', 'goals_completed_pct', 'late_days_pct',
            'leave_balance_utilization', 'disciplinary_cases_count',
            'promotion_count', 'salary_growth_pct', 'probation_period_months',
            'training_completed', 'feedback_360_avg', 'expense_claims_count',
            'travel_requests_count', 'is_remote', 'is_manager',
        ]

    def _extract_features(self, employee, db_stats):
        today = date.today()
        age = employee.age or 30
        service_years = employee.service_years or 1

        att = db_stats.get('attendance', {})
        total_att = att.get('total', 1)
        late_days = att.get('late', 0)
        present = att.get('present', 0)
        attendance_rate = present / max(total_att, 1)

        perf = db_stats.get('performance', [])
        avg_rating = float(np.mean([float(p.overall_rating) for p in perf if p.overall_rating])) if perf else 0

        goals = db_stats.get('goals', [])
        goals_completed = sum(1 for g in goals if g.status == 'completed')
        goals_pct = goals_completed / max(len(goals), 1)

        disc = db_stats.get('disciplinary', [])
        leave_util = db_stats.get('leave_utilization', 0.3)

        features = [
            age, service_years, employee.years_of_experience or 0,
            attendance_rate, avg_rating, goals_pct,
            late_days / max(total_att, 1), leave_util,
            len(disc), db_stats.get('promotions', 0),
            db_stats.get('salary_growth', 0),
            employee.probation_period_months or 6,
            db_stats.get('trainings_completed', 0),
            db_stats.get('feedback_avg', 0),
            db_stats.get('expense_count', 0), db_stats.get('travel_count', 0),
            1 if employee.work_location and 'remote' in (employee.work_location or '').lower() else 0,
            1 if (employee.job_title and any(t in (employee.job_title or '').lower()
                for t in ['manager', 'lead', 'head', 'director', 'supervisor'])) else 0,
        ]
        return np.array(features, dtype=float)

    def _generate_synthetic_data(self, employees_data):
        X, y = [], []
        np.random.seed(42)
        for ed in employees_data:
            f = ed['features']
            X.append(f)
            risk = 0
            if f[1] < 1: risk += 0.3
            if f[3] < 0.7: risk += 0.3
            if f[4] < 2.5: risk += 0.2
            if f[6] > 0.2: risk += 0.2
            if f[7] > 0.5: risk += 0.15
            if len(ed.get('disciplinary', [])) > 0: risk += 0.2
            if f[0] < 25: risk += 0.1
            if f[1] > 5: risk -= 0.15
            if f[5] > 0.8: risk -= 0.2
            if f[10] > 20: risk -= 0.15
            y.append(1 if risk > 0.45 else 0)
            if np.random.random() < 0.1:
                y[-1] = 1 - y[-1]
        return np.array(X), np.array(y)

    def predict(self, employee, db_stats):
        features = self._extract_features(employee, db_stats).reshape(1, -1)

        try:
            if not self._trained:
                employees_data = [{'features': features.flatten(), 'disciplinary': db_stats.get('disciplinary', [])}]
                X_synth, y_synth = self._generate_synthetic_data(employees_data)
                if len(np.unique(y_synth)) > 1:
                    X_scaled = self.scaler.fit_transform(X_synth)
                    self.model.fit(X_scaled, y_synth)
                    self._trained = True

            if self._trained:
                X_scaled = self.scaler.transform(features)
                proba = self.model.predict_proba(X_scaled)[0]
                risk_score = float(proba[1]) if len(proba) > 1 else 0.5
            else:
                risk_score = 0.5
        except Exception:
            risk_score = 0.5

        factors = []
        if features[0][3] < 0.7: factors.append('low_attendance')
        if features[0][4] < 2.5: factors.append('low_performance')
        if features[0][1] < 1: factors.append('recent_hire')
        if features[0][6] > 0.15: factors.append('frequent_lateness')
        if features[0][7] > 0.4: factors.append('high_leave_usage')
        if features[0][8] > 0: factors.append('disciplinary_issues')
        if features[0][10] < 5: factors.append('low_salary_growth')
        if features[0][0] < 25: factors.append('young_age')

        risk_level = 'high' if risk_score > 0.7 else 'medium' if risk_score > 0.35 else 'low'
        return {
            'risk_score': round(risk_score * 100, 1),
            'risk_level': risk_level,
            'factors': factors,
            'recommendations': self._get_recommendations(factors),
        }

    def _get_recommendations(self, factors):
        recs = []
        if 'low_attendance' in factors:
            recs.append('Implement flexible work hours or remote options')
        if 'low_performance' in factors:
            recs.append('Provide skill development training and mentorship')
        if 'recent_hire' in factors:
            recs.append('Strengthen onboarding and assign a buddy')
        if 'frequent_lateness' in factors:
            recs.append('Review workload and commute support')
        if 'high_leave_usage' in factors:
            recs.append('Conduct wellness check and offer counseling')
        if 'disciplinary_issues' in factors:
            recs.append('Schedule regular check-ins with manager')
        if 'low_salary_growth' in factors:
            recs.append('Review compensation and career progression')
        if 'young_age' in factors:
            recs.append('Create clear growth roadmap and learning opportunities')
        if not recs:
            recs.append('Continue current engagement practices')
        return recs
