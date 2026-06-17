import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

JOB_SKILL_MAP = {
    'software_engineer': ['python', 'javascript', 'sql', 'git', 'algorithms', 'data_structures'],
    'data_scientist': ['python', 'sql', 'machine_learning', 'statistics', 'deep_learning', 'nlp'],
    'devops_engineer': ['docker', 'kubernetes', 'aws', 'ci_cd', 'linux', 'terraform'],
    'product_manager': ['agile', 'scrum', 'analytics', 'stakeholder', 'roadmap', 'ux'],
    'designer': ['figma', 'sketch', 'photoshop', 'ui_ux', 'prototyping', 'design_systems'],
    'hr_manager': ['recruitment', 'onboarding', 'payroll', 'compliance', 'employee_relations', 'performance'],
    'finance_analyst': ['accounting', 'budgeting', 'forecasting', 'excel', 'financial_modeling', 'audit'],
    'marketing_manager': ['seo', 'sem', 'content', 'analytics', 'social_media', 'brand'],
}

class SkillsAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')

    def _get_role_skills(self, job_title):
        title_lower = (job_title or '').lower()
        for role, skills in JOB_SKILL_MAP.items():
            if role.replace('_', ' ') in title_lower:
                return skills
        return ['communication', 'teamwork', 'problem_solving', 'leadership']

    def analyze_gap(self, employee_skills, required_skills):
        emp_skills = set(s.lower().replace(' ', '_') for s in employee_skills)
        req_skills = set(s.lower().replace(' ', '_') for s in required_skills)
        matched = emp_skills & req_skills
        missing = req_skills - emp_skills
        extra = emp_skills - req_skills
        match_pct = len(matched) / max(len(req_skills), 1) * 100
        return {
            'total_required': len(req_skills), 'total_matched': len(matched),
            'total_missing': len(missing), 'match_percentage': round(match_pct, 1),
            'matched_skills': sorted(matched), 'missing_skills': sorted(missing),
            'extra_skills': sorted(extra),
        }

    def analyze_employee(self, employee, employee_skills, db_stats):
        job_title = employee.job_title or ''
        role_skills = self._get_role_skills(job_title)
        skill_names = [s.skill_name if hasattr(s, 'skill_name') else s for s in employee_skills]
        gap = self.analyze_gap(skill_names, role_skills)
        gap['employee_id'] = employee.id
        gap['employee_name'] = employee.full_name
        gap['job_title'] = job_title
        gap['role_required_skills'] = role_skills
        gap['employee_current_skills'] = skill_names
        if gap['match_percentage'] >= 80:
            gap['readiness'] = 'ready'
        elif gap['match_percentage'] >= 50:
            gap['readiness'] = 'moderate'
        else:
            gap['readiness'] = 'needs_training'

        recommendations = []
        for skill in gap['missing_skills']:
            recommendations.append({
                'skill': skill,
                'type': 'training_recommended',
                'estimated_time': '1-2 months' if skill in ['python', 'javascript', 'sql'] else '2-4 weeks',
            })
        if gap['match_percentage'] < 50:
            recommendations.append({
                'skill': 'team_collaboration',
                'type': 'mentorship',
                'estimated_time': 'ongoing',
            })
        gap['recommendations'] = recommendations
        return gap

    def find_similar_employees(self, target_skills, all_employees_with_skills):
        if not all_employees_with_skills:
            return []
        texts = [' '.join(target_skills)] + [' '.join(es) for _, es in all_employees_with_skills]
        try:
            tfidf = self.vectorizer.fit_transform(texts)
            sims = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
        except Exception:
            sims = np.zeros(len(all_employees_with_skills))
        results = []
        for i, (emp, _) in enumerate(all_employees_with_skills):
            score = float(sims[i]) if i < len(sims) else 0
            results.append({
                'employee_id': emp.id, 'employee_name': emp.full_name,
                'similarity_score': round(score * 100, 1),
            })
        results.sort(key=lambda x: x['similarity_score'], reverse=True)
        return results[:10]
