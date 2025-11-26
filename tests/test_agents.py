import unittest
import pandas as pd
from datetime import datetime

# Not: Çalıştırmak için proje kök dizininde: python -m unittest tests/test_agents.py
from agents.news_agent import NewsAgent
from agents.technical_agent import TechnicalAgent
from agents.social_media_agent import SocialMediaAgent

class TestAgents(unittest.TestCase):
    
    def setUp(self):
        """Her testten önce çalışır. Ortak yapılandırmayı hazırlar."""
        self.mock_config = {
            "agents": {
                "news_agent": {"weight": 0.3},
                "technical_agent": {"weight": 0.4},
                "social_media_agent": {"weight": 0.2}
            },
            "market": {"tickers": ["TEST"]},
            "system": {"log_level": "ERROR"} # Test çıktısını temiz tutmak için
        }

    def test_news_agent(self):
        """Haber ajanının duygu analizini test et."""
        agent = NewsAgent("news_agent", self.mock_config)
        
        # Test Verisi
        data = [
            {"title": "Record profits for the company", "description": "Great success", "source": "TestNews"},
            {"title": "Stock prices surge", "description": "Bull market confirmed", "source": "TestNews"}
        ]
        
        result = agent.analyze(data)
        
        self.assertIn("sentiment", result)
        self.assertGreater(result["sentiment"], 0.0, "Olumlu haberler pozitif sentiment üretmeli")
        self.assertLessEqual(result["confidence"], 1.0)

    def test_technical_agent(self):
        """Teknik ajanın RSI ve Trend analizini test et."""
        agent = TechnicalAgent("technical_agent", self.mock_config)
        
        # Test Verisi (Sürekli artan bir fiyat serisi oluştur)
        dates = pd.date_range(start="2023-01-01", periods=60)
        prices = [100 + i for i in range(60)] # 100, 101, 102...
        
        df = pd.DataFrame({
            "Open": prices, "High": prices, "Low": prices, 
            "Close": prices, "Volume": [1000]*60
        }, index=dates)
        
        result = agent.analyze(df)
        
        self.assertIn("sentiment", result)
        # Fiyat sürekli arttığı için SMA50 üzerinde olmalı -> Pozitif Trend
        self.assertTrue(result["details"]["Trend"] == "Bullish")

    def test_social_agent_empty_data(self):
        """Sosyal medya ajanı boş veriyle nasıl başa çıkıyor?"""
        agent = SocialMediaAgent("social_media_agent", self.mock_config)
        
        result = agent.analyze([])
        
        self.assertEqual(result["sentiment"], 0.0)
        self.assertEqual(result["confidence"], 0.0)

if __name__ == '__main__':
    unittest.main()