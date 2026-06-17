from app.ai.resume_parser import ResumeParser
from app.ai.attrition_predictor import AttritionPredictor
from app.ai.sentiment_analyzer import SentimentAnalyzer
from app.ai.skills_analyzer import SkillsAnalyzer
from app.ai.anomaly_detector import AnomalyDetector
from app.ai.engagement_scorer import EngagementScorer
from app.ai.performance_predictor import PerformancePredictor
from app.ai.chatbot import HRChatbot

resume_parser = ResumeParser()
attrition_predictor = AttritionPredictor()
sentiment_analyzer = SentimentAnalyzer()
skills_analyzer = SkillsAnalyzer()
anomaly_detector = AnomalyDetector()
engagement_scorer = EngagementScorer()
performance_predictor = PerformancePredictor()
chatbot = HRChatbot()

__all__ = [
    'resume_parser', 'attrition_predictor', 'sentiment_analyzer',
    'skills_analyzer', 'anomaly_detector', 'engagement_scorer',
    'performance_predictor', 'chatbot'
]
