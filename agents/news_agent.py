from typing import Dict, Any, List
from datetime import datetime
import statistics
from .base_agent import BaseAgent
from data.preprocessor import Preprocessor

class NewsAgent(BaseAgent):
    """
    Finansal haberleri analiz ederek piyasa duyarlılığını ölçen ajan.
    """

    def __init__(self, name: str, config: Dict[str, Any]):
        super().__init__(name, config)
        self.keywords = self.config.get("market", {}).get("tickers", [])
    
    def analyze(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Haber başlıklarını analiz eder.
        
        Args:
            data: Haber listesi [{'title': '...', 'source': '...', ...}, ...]
            
        Returns:
            Dict: Sentiment ve Confidence skorları.
        """
        if not data:
            self.logger.warning(f"{self.name}: Analiz edilecek veri yok.")
            return {
                "sentiment": 0.0,
                "confidence": 0.0,
                "timestamp": datetime.now().isoformat(),
                "details": {"news_count": 0}
            }

        sentiments = []
        relevant_news_count = 0

        for news_item in data:
            # 1. Metni temizle
            raw_text = news_item.get('title', '') + " " + news_item.get('description', '')
            clean_text = Preprocessor.clean_text(raw_text)
            
            # 2. Basit Duyarlılık Analizi (Demo Modu için Kural Bazlı)
            # İleride buraya LLM veya FinBERT modeli gelecek.
            score = self._calculate_simple_sentiment(clean_text)
            sentiments.append(score)
            relevant_news_count += 1

        # 3. Sonuçları Agrege Et (Ortalama al)
        avg_sentiment = statistics.mean(sentiments) if sentiments else 0.0
        
        # Güven skoru: Ne kadar çok haber varsa o kadar güvenilir (max 1.0)
        confidence = min(relevant_news_count * 0.2, 1.0) * self.confidence_score
        # Başlangıçta base_agent'ta confidence_score 0 olabilir, bunu override edelim
        confidence = min(relevant_news_count * 0.15 + 0.5, 1.0) # En az %50, haber sayısıyla artar

        result = {
            "sentiment": avg_sentiment,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat(),
            "details": {
                "news_count": relevant_news_count,
                "sources": [n.get('source') for n in data[:3]] # İlk 3 kaynağı logla
            }
        }
        
        # Çıktıyı doğrula ve sakla
        if self.validate_output(result):
            self.last_analysis = result
            self.logger.info(f"Analiz tamamlandı. Sentiment: {avg_sentiment:.2f}, Confidence: {confidence:.2f}")
            return result
        return {}

    def _calculate_simple_sentiment(self, text: str) -> float:
        """
        Demo amaçlı basit kelime bazlı skorlama.
        """
        positive_words = ['record', 'launch', 'upgrade', 'growth', 'profit', 'bull', 'gain', 'success']
        negative_words = ['issue', 'scrutiny', 'volatility', 'down', 'loss', 'bear', 'drop', 'fail', 'lawsuit']
        
        score = 0
        words = text.split()
        for word in words:
            if word in positive_words:
                score += 0.5
            elif word in negative_words:
                score -= 0.5
        
        # -1 ile 1 arasına sınırla
        return max(-1.0, min(1.0, score))