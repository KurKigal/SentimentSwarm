import numpy as np
from typing import Dict, Any, List

class BayesianNetwork:
    """
    Belirsizlik ölçümü ve olasılıksal çıkarım yapan modül.
    Ajanlar arasındaki anlaşmazlığı (disagreement) ölçerek sistemin
    kararından ne kadar emin olduğunu (Uncertainty) hesaplar.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        # Başlangıç inancı (Prior): Piyasa nötrdür (0.0)
        self.prior_mean = 0.0
        self.prior_variance = 1.0

    def calculate_uncertainty(self, agent_outputs: Dict[str, Dict]) -> float:
        """
        Ajanların tahminleri arasındaki varyansı (tutarsızlığı) hesaplar.
        
        Args:
            agent_outputs: Her ajanın {sentiment, confidence} çıktısı.
            
        Returns:
            float: 0.0 (Tam Kesinlik) - 1.0 (Tam Belirsizlik)
        """
        sentiments = []
        confidences = []
        
        for _, output in agent_outputs.items():
            sentiments.append(output.get("sentiment", 0.0))
            confidences.append(output.get("confidence", 0.0))
            
        if not sentiments:
            return 1.0
            
        # 1. Ajanlar Arası Anlaşmazlık (Variance of Sentiments)
        # Eğer biri +0.8, diğeri -0.8 diyorsa varyans yüksek olur -> Belirsizlik Yüksek.
        sentiment_variance = np.var(sentiments)
        
        # 2. Ortalama Güven Eksikliği (1 - Average Confidence)
        # Ajanlar hemfikir olsa bile (hepsi 0.1 sentiment), 
        # kendilerine güvenmiyorlarsa (confidence 0.2) belirsizlik yine yüksektir.
        avg_confidence = np.mean(confidences) if confidences else 0.0
        confidence_uncertainty = 1.0 - avg_confidence
        
        # İki faktörü birleştir
        # Varyans genelde 0-1 arasıdır (sentiment -1 ile 1 arası olduğu için max varyans 1'dir)
        total_uncertainty = (sentiment_variance * 0.5) + (confidence_uncertainty * 0.5)
        
        return min(1.0, max(0.0, total_uncertainty))

    def update_priors(self, feedback: float):
        """
        Gerçekleşen piyasa hareketine göre sistemi günceller.
        (İleri aşama: Reinforcement Learning entegrasyonu için hazırlık)
        """
        pass