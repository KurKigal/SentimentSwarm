import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

class TimeSeriesModel:
    """
    Fiyat hareketlerini tahmin etmek için kullanılan model.
    Demo modunda basit İstel Düzeltme (Exponential Smoothing) kullanır.
    İleride LSTM veya Prophet entegre edilebilir.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_type = "exponential_smoothing" # veya 'lstm', 'arima'

    def predict_next_movement(self, history: pd.DataFrame, days_ahead: int = 1) -> Dict[str, Any]:
        """
        Gelecek fiyat hareketi tahminini üretir.
        
        Args:
            history: Tarihsel OHLCV verisi (DataFrame)
            days_ahead: Kaç gün sonrası tahmin edilecek
            
        Returns:
            Dict: {'predicted_price': float, 'direction': 'UP'/'DOWN', 'confidence': float}
        """
        if history is None or history.empty:
            return {"predicted_price": 0.0, "direction": "NEUTRAL", "confidence": 0.0}

        # Kapanış fiyatlarını al
        closes = history['Close'].values
        
        # Basit bir tahmin algoritması: Weighted Moving Average
        # Son günlere daha fazla ağırlık ver
        weights = np.exp(np.linspace(-1., 0., len(closes)))
        weights /= weights.sum()
        
        prediction = np.dot(closes, weights)
        
        current_price = closes[-1]
        direction = "UP" if prediction > current_price else "DOWN"
        
        # Değişim yüzdesi
        change_pct = abs(prediction - current_price) / current_price
        
        # Güven skoru: Geçmiş volatilite düşükse güven artar
        volatility = np.std(closes[-10:]) / np.mean(closes[-10:]) if len(closes) > 10 else 0.1
        confidence = max(0.1, min(0.9, 1.0 - (volatility * 10)))

        return {
            "current_price": current_price,
            "predicted_price": prediction,
            "direction": direction,
            "change_pct": change_pct,
            "confidence": confidence
        }