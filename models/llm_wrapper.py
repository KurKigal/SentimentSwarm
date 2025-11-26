import logging
import random
from typing import Dict, Any, List

class LLMWrapper:
    """
    OpenAI, Anthropic veya yerel LLM'ler (Llama 3 vb.) ile iletişim kurmak için kullanılan sarmalayıcı sınıf.
    Sistemin metin anlama ve özetleme yeteneklerini yönetir.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("LLMWrapper")
        self.api_key = config.get("api_keys", {}).get("openai_api", "")
        self.demo_mode = config.get("system", {}).get("demo_mode", False)
        
        if not self.api_key and not self.demo_mode:
            self.logger.warning("API anahtarı bulunamadı. LLM özellikleri kısıtlı çalışacak.")

    def analyze_sentiment(self, text: str) -> float:
        """
        Verilen metnin duygu durumunu analiz eder (-1.0 ile 1.0 arası).
        """
        if self.demo_mode or not self.api_key:
            return self._mock_sentiment_analysis(text)
        
        # Buraya gerçek API çağrısı (örn. OpenAI ChatCompletion) gelecek
        # return self._call_openai_sentiment(text)
        return 0.0

    def generate_summary(self, texts: List[str]) -> str:
        """
        Birden fazla haber veya metni tek bir özet haline getirir.
        """
        if self.demo_mode:
            return "Demo Özet: Piyasalar genel olarak olumlu bir seyir izliyor."
            
        return "Gerçek özetleme için API anahtarı gereklidir."

    def _mock_sentiment_analysis(self, text: str) -> float:
        """
        Basit, kural tabanlı (heuristic) duygu analizi simülasyonu.
        """
        text = text.lower()
        positive_keywords = ['surge', 'jump', 'gain', 'profit', 'record', 'bull', 'high']
        negative_keywords = ['drop', 'fall', 'loss', 'crash', 'bear', 'risk', 'debt']
        
        score = 0
        for word in text.split():
            if word in positive_keywords:
                score += 0.2
            elif word in negative_keywords:
                score -= 0.2
                
        # Biraz rastgelelik ekle (LLM varyasyonu simülasyonu)
        noise = random.uniform(-0.1, 0.1)
        
        return max(-1.0, min(1.0, score + noise))