import pandas as pd
import re
from typing import List, Dict, Any, Union

class Preprocessor:
    """
    Ajanların veriyi işlemeden önce ihtiyaç duyduğu temizlik ve formatlama işlemlerini yapar.
    """
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Metin verilerini temizler: URL'leri, fazla boşlukları temizler.
        News ve Social Media ajanları için kritiktir.
        """
        if not isinstance(text, str):
            return ""
            
        # URL'leri kaldır
        text = re.sub(r'http\S+', '', text)
        # Özel karakterleri temizle (Sadece harf, sayı ve temel noktalama kalsın)
        text = re.sub(r'[^a-zA-Z0-9\s.,!?$]', '', text)
        # Fazla boşlukları tek boşluğa indir
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip().lower()

    @staticmethod
    def process_market_data(df: pd.DataFrame) -> pd.DataFrame:
        """
        Finansal zaman serisi verilerini hazırlar.
        - Eksik verileri doldurur.
        - Temel 'Returns' (Getiri) sütununu ekler.
        """
        df = df.copy()
        
        # Eksik verileri bir önceki günün verisiyle doldur (Forward Fill)
        df.fillna(method='ffill', inplace=True)
        # Hala eksik varsa (ilk satır gibi), 0 ile doldur veya sil
        df.fillna(0, inplace=True)
        
        # Yüzdesel değişimi hesapla (Returns)
        # Close fiyatı üzerinden hesaplanır
        if 'Close' in df.columns:
            df['Returns'] = df['Close'].pct_change()
            df['Returns'].fillna(0, inplace=True)
            
        return df

    @staticmethod
    def normalize_score(score: float, min_val: float, max_val: float) -> float:
        """
        Herhangi bir sayısal skoru -1.0 (Negatif) ile 1.0 (Pozitif) arasına normalize eder.
        Farklı ajanların çıktılarını birleştirmek için kullanılır.
        """
        if max_val == min_val:
            return 0.0
            
        # Önce 0 ile 1 arasına sıkıştır
        normalized = (score - min_val) / (max_val - min_val)
        
        # Sonra -1 ile 1 arasına genişlet: (x * 2) - 1
        return (normalized * 2) - 1

    @staticmethod
    def filter_relevant_news(news_list: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        Haber listesini belirli anahtar kelimelere göre filtreler.
        """
        if not keywords:
            return news_list
            
        filtered = []
        for news in news_list:
            text = news.get('title', '') + " " + news.get('description', '')
            text_lower = text.lower()
            
            # Anahtar kelimelerden herhangi biri geçiyorsa ekle
            if any(k.lower() in text_lower for k in keywords):
                filtered.append(news)
                
        return filtered