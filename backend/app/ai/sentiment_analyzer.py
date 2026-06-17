import re
import os

# Keep transformers fully offline: never hit the network for model downloads.
# This avoids slow SSL-failure retries when there is no internet / cert access.
os.environ.setdefault('HF_HUB_OFFLINE', '1')
os.environ.setdefault('TRANSFORMERS_OFFLINE', '1')
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY', '1')


class SentimentAnalyzer:
    def __init__(self):
        self._pipe = None
        self._tried = False  # only attempt to load the model once per process

    def _get_pipeline(self):
        if self._tried:
            return self._pipe
        self._tried = True
        try:
            from transformers import pipeline as _pipeline
            self._pipe = _pipeline(
                'sentiment-analysis',
                model='distilbert-base-uncased-finetuned-sst-2-english',
                framework='pt',
            )
        except Exception:
            # Model not cached locally / offline -> fall back to keyword scoring.
            self._pipe = None
        return self._pipe

    def analyze(self, text):
        if not text or not text.strip():
            return {'sentiment': 'neutral', 'positive': 0.33, 'negative': 0.33, 'neutral_score': 0.34, 'label': 'NEUTRAL'}

        pipe = self._get_pipeline()
        if pipe:
            try:
                result = pipe(text[:512])[0]
                label = result['label']
                score = result['score']
                if label == 'POSITIVE':
                    return {
                        'sentiment': 'positive', 'positive': round(score, 3),
                        'negative': round(1 - score, 3), 'neutral_score': 0,
                        'label': 'POSITIVE', 'confidence': round(score, 3),
                    }
                else:
                    return {
                        'sentiment': 'negative', 'positive': round(1 - score, 3),
                        'negative': round(score, 3), 'neutral_score': 0,
                        'label': 'NEGATIVE', 'confidence': round(score, 3),
                    }
            except Exception:
                pass

        words = text.lower().split()
        positive_words = {'good', 'great', 'excellent', 'happy', 'satisfied', 'love', 'wonderful',
            'amazing', 'fantastic', 'helpful', 'impressed', 'thankful', 'appreciate',
            'outstanding', 'perfect', 'best', 'positive', 'supportive', 'collaborative'}
        negative_words = {'bad', 'poor', 'terrible', 'unhappy', 'unsatisfied', 'hate', 'worst',
            'awful', 'horrible', 'frustrated', 'disappointed', 'angry', 'stressful',
            'useless', 'boring', 'negative', 'toxic', 'unfair', 'biased', 'harassment'}

        pos_count = sum(1 for w in words if w in positive_words)
        neg_count = sum(1 for w in words if w in negative_words)
        total = pos_count + neg_count

        if total == 0:
            return {'sentiment': 'neutral', 'positive': 0.33, 'negative': 0.33, 'neutral_score': 0.34, 'label': 'NEUTRAL'}

        pos_score = pos_count / total
        neg_score = neg_count / total
        label = 'POSITIVE' if pos_score > neg_score else 'NEGATIVE' if neg_score > pos_score else 'NEUTRAL'
        return {
            'sentiment': label.lower(), 'positive': round(pos_score, 3),
            'negative': round(neg_score, 3), 'neutral_score': round(1 - max(pos_score, neg_score), 3),
            'label': label, 'confidence': round(abs(pos_score - neg_score), 3),
        }

    def analyze_batch(self, texts):
        return [self.analyze(t) for t in texts]

    def analyze_feedback(self, feedback_list):
        if not feedback_list:
            return {
                'overall_sentiment': 'neutral', 'average_positive': 0.33,
                'average_negative': 0.33, 'positive_count': 0,
                'negative_count': 0, 'neutral_count': 0, 'total': 0,
            }
        results = [self.analyze(f) for f in feedback_list if f]
        if not results:
            return {'overall_sentiment': 'neutral', 'average_positive': 0.33, 'average_negative': 0.33, 'total': 0}
        avg_pos = sum(r['positive'] for r in results) / len(results)
        avg_neg = sum(r['negative'] for r in results) / len(results)
        pos_c = sum(1 for r in results if r['sentiment'] == 'positive')
        neg_c = sum(1 for r in results if r['sentiment'] == 'negative')
        neu_c = sum(1 for r in results if r['sentiment'] == 'neutral')
        overall = 'positive' if avg_pos > avg_neg else 'negative' if avg_neg > avg_pos else 'neutral'
        return {
            'overall_sentiment': overall, 'average_positive': round(avg_pos, 3),
            'average_negative': round(avg_neg, 3), 'positive_count': pos_c,
            'negative_count': neg_c, 'neutral_count': neu_c, 'total': len(results),
        }
