import pandas as pd
import numpy as np
from typing import Dict, Any
from datetime import datetime
from .base_agent import BaseAgent

class TechnicalAgent(BaseAgent):
    """
    Fiyat ve hacim verilerini analiz ederek teknik indikatörlere göre sinyal üretir.
    Kullandığı İndikatörler: RSI, SMA (Hareketli Ortalamalar).
    """

    def __init__(self, name: str, config: Dict[str, Any]):
        super().__init__(name, config)
        # Config'den indikatör ayarlarını al, yoksa varsayılanları kullan
        self.indicators = self.agent_config.get("indicators", ["RSI", "SMA_50"])

    def analyze(self, market_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Piyasa verilerini (OHLCV) analiz eder.
        
        Args:
            market_data: Tarih indeksli Open, High, Low, Close, Volume DataFrame'i.
        """
        if market_data is None or market_data.empty:
            return self._empty_result()

        # Verinin orijinalini bozmamak için kopyala
        df = market_data.copy()
        signals = []
        details = {}

        # --- 1. RSI Analizi ---
        # RSI < 30: Aşırı Satım (Al Sinyali +), RSI > 70: Aşırı Alım (Sat Sinyali -)
        rsi = self._calculate_rsi(df['Close'])
        current_rsi = rsi.iloc[-1]
        details['RSI'] = float(current_rsi)

        if current_rsi < 30:
            signals.append(0.8) # Güçlü Al
            details['RSI_Signal'] = 'Oversold (Buy)'
        elif current_rsi > 70:
            signals.append(-0.8) # Güçlü Sat
            details['RSI_Signal'] = 'Overbought (Sell)'
        else:
            signals.append(0.0) # Nötr
            details['RSI_Signal'] = 'Neutral'

        # --- 2. SMA (Hareketli Ortalama) Analizi ---
        # Fiyat 50 günlük ortalamanın üzerindeyse trend pozitiftir.
        if len(df) >= 50:
            sma_50 = df['Close'].rolling(window=50).mean().iloc[-1]
            current_price = df['Close'].iloc[-1]
            details['SMA_50'] = float(sma_50)
            
            if current_price > sma_50:
                signals.append(0.5) # Trend Yukarı
                details['Trend'] = 'Bullish'
            else:
                signals.append(-0.5) # Trend Aşağı
                details['Trend'] = 'Bearish'
        
        # --- Sonuçları Birleştir ---
        if not signals:
            return self._empty_result()

        avg_sentiment = np.mean(signals)
        
        # Teknik analizde veri net olduğu için güven skoru genellikle yüksektir
        confidence = 0.85
        
        result = {
            "sentiment": float(avg_sentiment),
            "confidence": confidence,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }

        if self.validate_output(result):
            self.last_analysis = result
            self.logger.info(f"Teknik Sinyal: {avg_sentiment:.2f} (RSI: {current_rsi:.1f})")
            return result
            
        return self._empty_result()

    def _calculate_rsi(self, series: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index (RSI) hesaplar."""
        delta = series.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        return 100 - (100 / (1 + rs))

    def _empty_result(self):
        return {
            "sentiment": 0.0,
            "confidence": 0.0, 
            "timestamp": datetime.now().isoformat(), 
            "details": {}
        }