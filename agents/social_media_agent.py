from typing import Dict, Any, List
from datetime import datetime
import statistics
from .base_agent import BaseAgent
from data.preprocessor import Preprocessor

class SocialMediaAgent(BaseAgent):
    """
    Twitter/X, Reddit gibi platformlardaki kullanıcı yorumlarını analiz eder.
    Haberlerden daha gürültülü (noisy) ama daha hızlı tepki veren bir sinyaldir.
    """

    def __init__(self, name: str, config: Dict[str, Any]):
        super().__init__(name, config)
        self.platform_weights = {"twitter": 0.6, "reddit": 0.4}

    def analyze(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Sosyal medya postlarını analiz eder.
        
        Args:
            data: Post listesi [{'text': '...', 'user': '...', 'likes': 10}, ...]
        """
        if not data:
            return self._empty_result()

        sentiments = []
        total_interactions = 0 # Beğeni/RT sayısı güven skorunu etkilemeli

        for post in data:
            text = Preprocessor.clean_text(post.get('text', ''))
            
            # Basit Sentiment Analizi
            # Sosyal medya jargonuna özel kelimeler
            score = 0.0
            if 'bullish' in text or 'moon' in text or 'rocket' in text or 'buy' in text:
                score = 0.8
            elif 'bearish' in text or 'crash' in text or 'scam' in text or 'sell' in text:
                score = -0.8
            
            # Etkileşim (Engagement) Ağırlıklandırması (Demo verisinde yoksa 1 varsay)
            interaction = post.get('likes', 1) + post.get('retweets', 0)
            total_interactions += interaction
            
            # Skoru listeye etkileşim ağırlıklı eklemek yerine basit ortalama (şimdilik)
            sentiments.append(score)

        if not sentiments:
            return self._empty_result()

        avg_sentiment = statistics.mean(sentiments)
        
        # Sosyal medya çok değişkendir, güven skoru genelde haberden düşük olmalı
        # Ancak hacim (post sayısı) yüksekse güven artar.
        volume_confidence = min(len(data) * 0.1, 0.8)
        
        result = {
            "sentiment": avg_sentiment,
            "confidence": volume_confidence,
            "timestamp": datetime.now().isoformat(),
            "details": {
                "post_volume": len(data),
                "total_interaction": total_interactions
            }
        }
        
        if self.validate_output(result):
            self.last_analysis = result
            self.logger.info(f"Sosyal sinyal: {avg_sentiment:.2f} (Hacim: {len(data)})")
            return result
        
        return self._empty_result()

    def _empty_result(self):
        return {
            "sentiment": 0.0,
            "confidence": 0.0,
            "timestamp": datetime.now().isoformat(),
            "details": {}
        }