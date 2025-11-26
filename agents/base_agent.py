import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
import os

class BaseAgent(ABC):
    """
    Tüm özel ajanların (News, Technical, Social, Macro) miras alacağı 
    soyut temel sınıf. Ortak özellikleri ve zorunlu metodları tanımlar.
    """

    def __init__(self, name: str, config: Dict[str, Any]):
        """
        Ajanı başlatır.
        
        Args:
            name (str): Ajanın benzersiz ismi.
            config (Dict): Tüm sistem konfigürasyonu.
        """
        self.name = name
        self.config = config
        self.agent_config = config.get("agents", {}).get(name, {})
        
        # Loglama ayarları
        self.logger = logging.getLogger(self.name)
        logging.basicConfig(level=config.get("system", {}).get("log_level", "INFO"))
        
        # Ajanın durumu
        self.last_analysis = None
        self.confidence_score = 0.0
        self.weight = self.agent_config.get("weight", 0.25)

        self.logger.info(f"{self.name} başlatıldı. Ağırlık: {self.weight}")

    @abstractmethod
    def analyze(self, data: Any) -> Dict[str, Any]:
        """
        Veriyi analiz edip sentiment ve güven skoru döndüren soyut metod.
        Her ajan bunu kendi mantığına göre doldurmak ZORUNDADIR.
        
        Args:
            data: Analiz edilecek veri (Metin, DataFrame, JSON vb.)
            
        Returns:
            Dict: {
                'sentiment': float (-1.0 ile 1.0 arası),
                'confidence': float (0.0 ile 1.0 arası),
                'details': {},
                'timestamp': str
            }
        """
        pass

    def update_weight(self, performance_score: float):
        """
        Ajanın performansına göre sistemdeki ağırlığını günceller.
        (Reinforcement Learning yapısı için temel)
        """
        old_weight = self.weight
        # Basit bir öğrenme oranı ile ağırlık güncelleme (Learning Rate: 0.05)
        learning_rate = 0.05
        self.weight = old_weight + learning_rate * (performance_score - old_weight)
        
        # Ağırlık negatif olamaz
        self.weight = max(0.01, self.weight)
        
        self.logger.info(f"{self.name} ağırlığı güncellendi: {old_weight:.2f} -> {self.weight:.2f}")

    def validate_output(self, result: Dict[str, Any]) -> bool:
        """
        Ajanın ürettiği çıktının formatını kontrol eder.
        """
        required_keys = ['sentiment', 'confidence', 'timestamp']
        if not all(key in result for key in required_keys):
            self.logger.error(f"{self.name} hatalı çıktı üretti: Anahtarlar eksik.")
            return False
        
        if not (-1.0 <= result['sentiment'] <= 1.0):
            self.logger.warning(f"{self.name} sentiment değeri sınır dışı: {result['sentiment']}")
            # Değeri kırp
            result['sentiment'] = max(-1.0, min(1.0, result['sentiment']))
            
        return True

    def get_state(self) -> Dict[str, Any]:
        """Ajanın o anki durumunu döndürür."""
        return {
            "name": self.name,
            "weight": self.weight,
            "last_analysis": self.last_analysis
        }