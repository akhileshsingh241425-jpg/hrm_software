import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILL_DB = {
    'python': ['python', 'django', 'flask', 'fastapi', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch'],
    'javascript': ['javascript', 'typescript', 'react', 'vue', 'angular', 'node', 'express', 'jquery'],
    'java': ['java', 'spring', 'hibernate', 'j2ee', 'microservices'],
    'sql': ['sql', 'mysql', 'postgresql', 'oracle', 'mongodb', 'nosql', 'database'],
    'devops': ['docker', 'kubernetes', 'jenkins', 'ci/cd', 'terraform', 'ansible', 'aws', 'azure', 'gcp'],
    'frontend': ['html', 'css', 'scss', 'tailwind', 'bootstrap', 'redux', 'webpack'],
    'mobile': ['android', 'ios', 'kotlin', 'swift', 'react native', 'flutter'],
    'data_science': ['machine learning', 'deep learning', 'nlp', 'computer vision', 'data analysis', 'statistics'],
    'management': ['project management', 'team management', 'agile', 'scrum', 'leadership', 'stakeholder'],
}

SKILL_SYNONYMS = {}
for cat, skills in SKILL_DB.items():
    for s in skills:
        SKILL_SYNONYMS[s] = cat

class ResumeParser:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        self._fitted = False

    def extract_skills(self, text):
        text_lower = text.lower()
        found = set()
        for cat, skills in SKILL_DB.items():
            for skill in skills:
                if skill in text_lower:
                    found.add(cat)
                    break
        for word in text_lower.split():
            if word in SKILL_SYNONYMS:
                found.add(SKILL_SYNONYMS[word])
        return sorted(found)

    def extract_experience(self, text):
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'experience\s*(?:of)?\s*(\d+)\+?\s*years?',
            r'(\d+)\s*yr',
        ]
        max_exp = 0
        for p in patterns:
            matches = re.findall(p, text.lower())
            for m in matches:
                try:
                    max_exp = max(max_exp, int(m))
                except ValueError:
                    pass
        return max_exp

    def extract_education(self, text):
        edu_keywords = {
            'phd': 'PhD', 'masters': "Master's", 'master': "Master's",
            'bachelors': "Bachelor's", 'bachelor': "Bachelor's",
            'b.tech': "Bachelor's", 'm.tech': "Master's",
            'mba': 'MBA', 'bba': "Bachelor's",
            'bca': "Bachelor's", 'mca': "Master's",
            'b.sc': "Bachelor's", 'm.sc': "Master's",
            'b.com': "Bachelor's", 'm.com': "Master's",
            'ba': "Bachelor's", 'ma': "Master's",
            'high school': 'High School', 'diploma': 'Diploma',
            'ph.d': 'PhD', 'doctorate': 'PhD',
        }
        text_lower = text.lower()
        found = set()
        for kw, degree in edu_keywords.items():
            if kw in text_lower:
                found.add(degree)
        if "Master's" in found and "Bachelor's" in found:
            found.discard("Bachelor's")
            found.discard("Master's")
            found.add("Master's")
            found.add("Bachelor's")
        return sorted(found, key=lambda x: ['PhD', "Master's", "Bachelor's", 'MBA', 'Diploma', 'High School'].index(x) if x in ['PhD', "Master's", "Bachelor's", 'MBA', 'Diploma', 'High School'] else 99)

    def parse_resume(self, text):
        return {
            'skills': self.extract_skills(text),
            'experience_years': self.extract_experience(text),
            'education': self.extract_education(text),
            'text_length': len(text),
        }

    def match_candidates(self, job_requirements, candidates):
        texts = [job_requirements] + [c.get('resume_text', '') for c in candidates]
        try:
            tfidf = self.vectorizer.fit_transform(texts)
            similarities = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
        except Exception:
            similarities = np.zeros(len(candidates))

        results = []
        for i, cand in enumerate(candidates):
            parsed = self.parse_resume(cand.get('resume_text', ''))
            job_skills = self.extract_skills(job_requirements)
            cand_skills = parsed['skills']
            skill_match = len(set(job_skills) & set(cand_skills)) / max(len(job_skills), 1)
            exp_match = min(parsed['experience_years'] / max(self.extract_experience(job_requirements), 1), 1.0)
            semantic_score = float(similarities[i]) if i < len(similarities) else 0
            overall = (skill_match * 0.5) + (exp_match * 0.25) + (semantic_score * 0.25)
            results.append({
                'candidate_id': cand.get('id', i),
                'name': cand.get('name', f'Candidate {i+1}'),
                'overall_score': round(overall * 100, 1),
                'skill_match': round(skill_match * 100, 1),
                'experience_match': round(exp_match * 100, 1),
                'semantic_score': round(semantic_score * 100, 1),
                'matched_skills': cand_skills,
                'missing_skills': list(set(job_skills) - set(cand_skills)),
                'parsed_experience': parsed['experience_years'],
                'parsed_education': parsed['education'],
            })
        results.sort(key=lambda x: x['overall_score'], reverse=True)
        return results
