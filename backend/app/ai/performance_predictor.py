import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

class PerformancePredictor:
    def __init__(self):
        self.model = LinearRegression()
        self.scaler = StandardScaler()
        self._trained = False

    def _extract_features(self, employee, db_stats):
        att = db_stats.get('attendance', {})
        total_att = att.get('total', 1)
        present = att.get('present', 0)
        attendance_rate = present / max(total_att, 1)
        late_rate = att.get('late', 0) / max(total_att, 1)

        goals = db_stats.get('goals', [])
        goals_completed = sum(1 for g in goals if g.status == 'completed')
        goals_pct = goals_completed / max(len(goals), 1)

        service_years = employee.service_years or 0
        exp_years = employee.years_of_experience or 0

        feedback = db_stats.get('feedback_360', [])
        feedback_avg = np.mean([f.overall for f in feedback if f.overall]) / 5.0 if feedback else 0.5

        training = min(db_stats.get('trainings_completed', 0) / 10.0, 1.0)
        disc_count = len(db_stats.get('disciplinary', []))
        total_leave = db_stats.get('total_leave_taken', 0)

        return np.array([
            attendance_rate, late_rate, goals_pct, service_years,
            exp_years, feedback_avg, training, disc_count, total_leave
        ], dtype=float)

    def predict(self, employee, db_stats):
        features = self._extract_features(employee, db_stats)
        X = features.reshape(1, -1)

        if not self._trained:
            np.random.seed(42)
            n = max(10, len(db_stats.get('peers', [])) + 1)
            X_synth = np.random.randn(n, len(features))
            y_synth = np.clip(
                2.5 + X_synth[:, 0] * 1.5 - X_synth[:, 1] * 0.5 + X_synth[:, 2] * 1.0 +
                X_synth[:, 5] * 0.8 - X_synth[:, 7] * 0.5 + np.random.randn(n) * 0.3,
                1.0, 5.0
            )
            try:
                X_scaled = self.scaler.fit_transform(X_synth)
                self.model.fit(X_scaled, y_synth)
                self._trained = True
            except Exception:
                pass

        if self._trained:
            try:
                X_scaled = self.scaler.transform(X)
                predicted = float(np.clip(self.model.predict(X_scaled)[0], 1.0, 5.0))
            except Exception:
                predicted = self._baseline_predict(features)
        else:
            predicted = self._baseline_predict(features)

        factors = []
        if features[0] < 0.7: factors.append({'factor': 'attendance', 'impact': 'negative', 'detail': 'Below average attendance rate'})
        if features[1] > 0.15: factors.append({'factor': 'punctuality', 'impact': 'negative', 'detail': 'Frequent late arrivals'})
        if features[2] > 0.7: factors.append({'factor': 'goal_completion', 'impact': 'positive', 'detail': 'Strong goal completion rate'})
        if features[5] > 0.7: factors.append({'factor': 'peer_feedback', 'impact': 'positive', 'detail': 'Good 360 feedback scores'})
        if features[6] > 0.5: factors.append({'factor': 'training', 'impact': 'positive', 'detail': 'Active in training programs'})
        if features[7] > 0: factors.append({'factor': 'disciplinary', 'impact': 'negative', 'detail': 'Has disciplinary cases'})

        return {
            'employee_id': employee.id,
            'employee_name': employee.full_name,
            'predicted_rating': round(predicted, 2),
            'predicted_category': 'excellent' if predicted >= 4.0 else 'good' if predicted >= 3.0 else 'average' if predicted >= 2.5 else 'needs_improvement',
            'confidence': round(min(abs(predicted - 3.0) / 2.0, 0.95), 3),
            'factors': factors,
            'recommendations': [
                f"Focus on {'maintaining' if f['impact'] == 'positive' else 'improving'} {f['factor']}"
                for f in factors
            ],
        }

    def _baseline_predict(self, features):
        score = 3.0
        score += (features[0] - 0.75) * 2.0
        score -= features[1] * 1.5
        score += (features[2] - 0.5) * 1.0
        score += (features[5] - 0.5) * 0.8
        score += features[6] * 0.5
        score -= features[7] * 0.5
        return float(np.clip(score, 1.0, 5.0))
