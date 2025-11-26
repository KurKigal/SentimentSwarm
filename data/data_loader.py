import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging
import random

class DataLoader:
    """
    Dış kaynaklardan veya demo modunda sentetik olarak veri yükler.
    News, Market (Fiyat), Social Media ve Macro verilerini sağlar.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("DataLoader")
        self.demo_mode = config.get("system", {}).get("demo_mode", False)
        self.tickers = config.get("market", {}).get("tickers", [])
        
        if self.demo_mode:
            self.logger.info("DataLoader DEMO modunda başlatıldı. Sentetik veriler kullanılacak.")

    def load_market_data(self, ticker: str, days: int = 100) -> pd.DataFrame:
        """
        Hisse senedi verilerini yükler.
        GÜNCELLEME: Varsayılan gün sayısı 30'dan 100'e çıkarıldı (SMA-50 hesaplanabilsin diye).
        """
        if self.demo_mode:
            return self._generate_market_data(ticker, days)
        else:
            self.logger.warning("Canlı veri modu henüz aktif değil, demo verisi dönülüyor.")
            return self._generate_market_data(ticker, days)

    def load_news_data(self, ticker: str) -> List[Dict[str, Any]]:
        if self.demo_mode:
            return self._generate_news_data(ticker)

    def load_social_media_data(self, ticker: str) -> List[Dict[str, Any]]:
        if self.demo_mode:
            return self._generate_social_data(ticker)

    def load_macro_data(self) -> Dict[str, float]:
        if self.demo_mode:
            return {
                "GDP_Growth": 2.1,
                "CPI": 3.4,
                "Interest_Rate": 5.25,
                "Unemployment": 3.8
            }

    # --- Demo Veri Üreticileri ---
    
    def _generate_market_data(self, ticker: str, days: int) -> pd.DataFrame:
        dates = pd.date_range(end=datetime.now(), periods=days)
        base_price = 150.0 if "AAPL" in ticker else (2000.0 if "ETH" in ticker else 100.0)
        
        data = []
        price = base_price
        for date in dates:
            change_pct = np.random.normal(0, 0.02)
            price = price * (1 + change_pct)
            
            high = price * (1 + abs(np.random.normal(0, 0.01)))
            low = price * (1 - abs(np.random.normal(0, 0.01)))
            
            data.append({
                "Date": date,
                "Open": price * (1 + np.random.normal(0, 0.005)),
                "High": high,
                "Low": low,
                "Close": price,
                "Volume": int(np.random.normal(1000000, 200000))
            })
        
        return pd.DataFrame(data).set_index("Date")

    def _generate_news_data(self, ticker: str) -> List[Dict[str, Any]]:
        positive_templates = [
            f"{ticker} announces record breaking quarterly earnings.",
            f"{ticker} launches new revolutionary product.",
            f"Analysts upgrade {ticker} to 'Buy' rating.",
            f"Institutional investors increase stake in {ticker}."
        ]
        negative_templates = [
            f"Supply chain issues hit {ticker} production lines.",
            f"{ticker} faces regulatory scrutiny over new policy.",
            f"Market volatility impacts {ticker} stock performance.",
            f"CEO of {ticker} steps down amid controversy."
        ]
        
        all_news = positive_templates + negative_templates
        selected_news = random.sample(all_news, k=3)
        
        return [
            {"timestamp": datetime.now().isoformat(), "title": news, "source": "DemoNewsWire"} 
            for news in selected_news
        ]

    def _generate_social_data(self, ticker: str) -> List[Dict[str, Any]]:
        sentiments = ["bullish", "bearish", "neutral"]
        users = ["crypto_king", "wallstreet_bets", "value_investor", "chart_master"]
        
        data = []
        for _ in range(5):
            sentiment = random.choice(sentiments)
            user = random.choice(users)
            text = f"Looking at ${ticker}, chart patterns encompass {sentiment} signals right now! #stocks"
            data.append({"timestamp": datetime.now().isoformat(), "text": text, "user": user})
            
        return data