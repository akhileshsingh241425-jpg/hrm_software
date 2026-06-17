import numpy as np
from sklearn.ensemble import IsolationForest
from collections import defaultdict

class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42, n_estimators=50)
        self._trained = False

    def detect_expense_anomalies(self, claims):
        if len(claims) < 3:
            return [self._flag_single(c) for c in claims]

        amounts = np.array([float(c.amount) for c in claims]).reshape(-1, 1)
        try:
            self.model.fit(amounts)
            preds = self.model.predict(amounts)
            scores = self.model.score_samples(amounts)
            self._trained = True
        except Exception:
            preds = np.ones(len(claims))
            scores = np.zeros(len(claims))

        results = []
        for i, claim in enumerate(claims):
            is_anomaly = preds[i] == -1 if self._trained else False
            amount = float(claim.amount)
            stats = self._compute_stats(amounts)
            z_score = (amount - stats['mean']) / max(stats['std'], 1)

            reasons = []
            if is_anomaly:
                reasons.append('statistical_outlier')
            if z_score > 2:
                reasons.append('amount_high_variance')
            if amount > stats['median'] * 3:
                reasons.append('3x_above_median')
            if amount > stats['p95']:
                reasons.append('above_95th_percentile')
            if amount > 100000:
                reasons.append('very_high_amount')

            results.append({
                'claim_id': claim.id,
                'employee_id': claim.employee_id,
                'amount': amount,
                'expense_date': claim.expense_date.isoformat() if claim.expense_date else None,
                'description': claim.description or '',
                'is_anomaly': bool(is_anomaly) or len(reasons) > 1,
                'anomaly_score': round(float(1 / (1 + np.exp(-scores[i]))) if self._trained else 0.5, 3),
                'z_score': round(float(z_score), 2),
                'reasons': reasons,
                'severity': 'critical' if is_anomaly and z_score > 3 else 'high' if is_anomaly else 'medium' if reasons else 'normal',
                'department_stats': {
                    'mean': round(float(stats['mean']), 2),
                    'median': round(float(stats['median']), 2),
                    'std': round(float(stats['std']), 2),
                    'p95': round(float(stats['p95']), 2),
                },
            })
        results.sort(key=lambda x: x['anomaly_score'], reverse=True)
        return results

    def detect_attendance_anomalies(self, attendance_records):
        if len(attendance_records) < 5:
            return []

        by_employee = defaultdict(list)
        for a in attendance_records:
            by_employee[a.employee_id].append(a)

        results = []
        for eid, records in by_employee.items():
            total = len(records)
            absent = sum(1 for r in records if r.status == 'absent')
            late = sum(1 for r in records if r.status == 'late')
            half = sum(1 for r in records if r.status == 'half_day')
            absent_rate = absent / max(total, 1)
            late_rate = late / max(total, 1)

            reasons = []
            if absent_rate > 0.3: reasons.append('high_absenteeism')
            if late_rate > 0.2: reasons.append('frequent_lateness')
            if half > total * 0.2: reasons.append('frequent_half_days')

            if reasons:
                results.append({
                    'employee_id': eid,
                    'total_records': total,
                    'absent_rate': round(absent_rate, 2),
                    'late_rate': round(late_rate, 2),
                    'anomaly_types': reasons,
                    'severity': 'high' if absent_rate > 0.4 else 'medium',
                })
        return results

    def _compute_stats(self, arr):
        return {
            'mean': float(np.mean(arr)),
            'median': float(np.median(arr)),
            'std': float(np.std(arr)),
            'p95': float(np.percentile(arr, 95)),
        }

    def _flag_single(self, claim):
        amount = float(claim.amount)
        is_anomaly = amount > 50000
        return {
            'claim_id': claim.id, 'employee_id': claim.employee_id,
            'amount': amount, 'is_anomaly': is_anomaly,
            'anomaly_score': 0.5 if is_anomaly else 0.1,
            'z_score': 0, 'reasons': ['high_amount'] if is_anomaly else [],
            'severity': 'medium' if is_anomaly else 'normal',
        }
