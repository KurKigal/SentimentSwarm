from typing import Dict, Any
from datetime import datetime
from .base_agent import BaseAgent

class MacroAgent(BaseAgent):
    """
    Ekonomik göstergeleri (Enflasyon, Faiz, Büyüme) analiz ederek 
    genel piyasa iklimini belirler.
    """

    def __init__(self, name: str, config: Dict[str, Any]):
        super().__init__(name, config)

    def analyze(self, macro_data: Dict[str, float]) -> Dict[str, Any]:
        """
        Makro verileri analiz eder.
        
        Args:
            macro_data: {'Interest_Rate': 5.25, 'CPI': 3.4, 'GDP_Growth': 2.1} vb.
        """
        if not macro_data:
            return self._empty_result()

        score = 0.0
        details = {}

        # 1. Faiz Oranı Analizi (Interest Rate)
        # Yüksek faiz genellikle riskli varlıklar (hisse/kripto) için kötüdür.
        ir = macro_data.get('Interest_Rate', 0)
        details['Interest_Rate'] = ir
        if ir > 5.0:
            score -= 0.4 # Sıkı para politikası (Negatif)
        elif ir < 2.0:
            score += 0.4 # Gevşek para politikası (Pozitif)

        # 2. Enflasyon Analizi (CPI - Consumer Price Index)
        # Çok yüksek enflasyon belirsizlik yaratır.
        cpi = macro_data.get('CPI', 0)
        details['CPI'] = cpi
        if cpi > 4.0:
            score -= 0.3 # Yüksek enflasyon riski
        elif 1.0 <= cpi <= 3.0:
            score += 0.2 # İdeal enflasyon aralığı

        # 3. Büyüme Analizi (GDP Growth)
        gdp = macro_data.get('GDP_Growth', 0)
        details['GDP'] = gdp
        if gdp > 2.0:
            score += 0.3 # Ekonomik büyüme pozitif
        elif gdp < 0:
            score -= 0.5 # Resesyon korkusu

        # Skoru -1 ile 1 arasına sıkıştır
        final_sentiment = max(-1.0, min(1.0, score))
        
        # Makro veriler genellikle geç açıklanır (lagging indicator), 
        # bu yüzden güven skoru orta seviyededir.
        confidence = 0.60

        result = {
            "sentiment": final_sentiment,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }

        if self.validate_output(result):
            self.last_analysis = result
            self.logger.info(f"Makro Görünüm: {final_sentiment:.2f}")
            return result
            
        return self._empty_result()

    def _empty_result(self):
        return {
            "sentiment": 0.0, 
            "confidence": 0.0, 
            "timestamp": datetime.now().isoformat(), 
            "details": {}
        }