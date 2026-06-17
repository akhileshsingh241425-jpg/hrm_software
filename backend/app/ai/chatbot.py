import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HR_FAQ = [
    {
        'question': 'How do I apply for leave?',
        'answer': 'You can apply for leave by going to the Leave Management section in the HRM portal. Select the leave type, specify dates, provide a reason, and submit for approval.',
        'keywords': ['leave', 'apply', 'vacation', 'holiday', 'off', 'time off', 'day off'],
    },
    {
        'question': 'What is the company maternity leave policy?',
        'answer': 'The company provides 26 weeks of paid maternity leave as per the Maternity Benefit Act. You are eligible if you have completed 80 days of service.',
        'keywords': ['maternity', 'pregnancy', 'maternal', 'maternity leave'],
    },
    {
        'question': 'How do I reset my password?',
        'answer': 'You can reset your password by clicking on "Forgot Password" on the login page. You will receive a password reset link on your registered email.',
        'keywords': ['password', 'reset', 'forgot', 'login', 'credentials'],
    },
    {
        'question': 'What is the work from home policy?',
        'answer': 'Employees can work from home up to 2 days per week with manager approval. WFH requests must be submitted 24 hours in advance.',
        'keywords': ['wfh', 'work from home', 'remote', 'home office', 'telecommute'],
    },
    {
        'question': 'How are bonuses calculated?',
        'answer': 'Bonuses are calculated based on performance ratings, company profits, and individual contributions. Annual bonuses are typically paid in March.',
        'keywords': ['bonus', 'bonuses', 'incentive', 'performance bonus'],
    },
    {
        'question': 'What is the probation period?',
        'answer': 'The standard probation period is 6 months. It may be extended up to 3 additional months based on performance review.',
        'keywords': ['probation', 'trial period', 'probation period'],
    },
    {
        'question': 'How do I submit expense claims?',
        'answer': 'Go to the Expense Management section, click on "New Claim", fill in the details including amount, date, description, and attach the bill/receipt.',
        'keywords': ['expense', 'claim', 'reimbursement', 'bill', 'receipt'],
    },
    {
        'question': 'What is the company attendance policy?',
        'answer': 'The standard work hours are 9:00 AM to 6:00 PM (Monday to Friday). Late arrival beyond 15 minutes is marked as late. More than 3 late marks in a month lead to a half day deduction.',
        'keywords': ['attendance', 'late', 'punctual', 'timing', 'work hours', 'office hours'],
    },
    {
        'question': 'How do I request training?',
        'answer': 'You can request training by talking to your manager or submitting a training request in the Performance section. Approved trainings are scheduled by the HR team.',
        'keywords': ['training', 'course', 'workshop', 'learning', 'development', 'upskill'],
    },
    {
        'question': 'What is the leave encashment policy?',
        'answer': 'Unused leave can be encashed at the time of resignation or retirement. Maximum 30 days of unused leave can be encashed at your current basic salary rate.',
        'keywords': ['encashment', 'leave encashment', 'unused leave', 'leave balance'],
    },
    {
        'question': 'How do I check my payslip?',
        'answer': 'Payslips are available in the Payroll section of the HRM portal. You can view and download payslips for any processed month.',
        'keywords': ['payslip', 'salary slip', 'pay slip', 'salary', 'payroll'],
    },
    {
        'question': 'What is the company PF contribution?',
        'answer': 'The company contributes 12% of your basic salary towards PF (Employee Provident Fund), matching your own contribution.',
        'keywords': ['pf', 'provident fund', 'epf', 'pension', 'retirement'],
    },
    {
        'question': 'How do I report harassment?',
        'answer': 'You can report harassment or any misconduct through the POSH committee. Complaints can be filed anonymously through the Discipline section or by emailing posh@company.com.',
        'keywords': ['harassment', 'posh', 'complaint', 'misconduct', 'abuse', 'discrimination'],
    },
    {
        'question': 'What is the notice period for resignation?',
        'answer': 'The notice period is 60 days for permanent employees, 30 days for probation employees, and 15 days for interns. Buyout options are available.',
        'keywords': ['notice', 'resignation', 'resign', 'notice period', 'quit', 'leaving'],
    },
    {
        'question': 'How do I update my personal information?',
        'answer': 'You can update your personal information in the My Profile section. Changes to bank details require HR verification.',
        'keywords': ['profile', 'update', 'personal info', 'contact', 'address change'],
    },
]

class HRChatbot:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=500)
        self._fitted = False
        self._faq_vectors = None
        self._prepare_faq()

    def _prepare_faq(self):
        questions = [faq['question'] for faq in HR_FAQ]
        try:
            self._faq_vectors = self.vectorizer.fit_transform(questions)
            self._fitted = True
        except Exception:
            self._fitted = False

    def ask(self, query):
        if not query or not query.strip():
            return {'answer': 'Please ask a question about HR policies.', 'confidence': 0, 'related_questions': []}

        query_lower = query.lower()
        for faq in HR_FAQ:
            if any(kw in query_lower for kw in faq['keywords']):
                related = [f['question'] for f in HR_FAQ[:5] if f['question'] != faq['question']][:3]
                return {
                    'answer': faq['answer'],
                    'confidence': 0.95,
                    'matched_faq': faq['question'],
                    'related_questions': related,
                }

        if self._fitted:
            try:
                query_vec = self.vectorizer.transform([query])
                sims = cosine_similarity(query_vec, self._faq_vectors).flatten()
                best_idx = np.argmax(sims)
                best_score = float(sims[best_idx])

                if best_score > 0.3:
                    faq = HR_FAQ[best_idx]
                    related = [HR_FAQ[i]['question'] for i in np.argsort(sims)[-4:-1][::-1]]
                    return {
                        'answer': faq['answer'],
                        'confidence': round(best_score, 3),
                        'matched_faq': faq['question'],
                        'related_questions': list(reversed(related)),
                    }
            except Exception:
                pass

        return {
            'answer': "I'm not sure about that. Please contact HR at hr@company.com or visit the HR department for assistance.",
            'confidence': 0.1,
            'matched_faq': None,
            'related_questions': [faq['question'] for faq in HR_FAQ[:3]],
        }

    def suggest(self, query):
        result = self.ask(query)
        if result['matched_faq']:
            return result
        return {
            'answer': f"Did you mean one of these?",
            'suggestions': [faq['question'] for faq in HR_FAQ[:5]],
            'confidence': 0,
        }
