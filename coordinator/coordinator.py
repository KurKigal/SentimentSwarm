import logging
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

# Ajanları ve Veri Yükleyiciyi içe aktar
from agents.news_agent import NewsAgent
from agents.technical_agent import TechnicalAgent
from agents.social_media_agent import SocialMediaAgent
from agents.macro_agent import MacroAgent
from data.data_loader import DataLoader
from .bayesian_network import BayesianNetwork

class Coordinator:
    """
    Tüm ajanları yöneten ve analiz sürecini koordine eden ana sınıf.
    Veriyi dağıtır, ajanları çalıştırır ve sonuçları birleştirir.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Coordinator")
        
        # 1. Veri Yükleyiciyi Başlat
        self.data_loader = DataLoader(config)
        
        # 2. İstatistikçi Modülü (Bayesian Network) Başlat
        self.bayesian_net = BayesianNetwork(config)
        
        # 3. Ajanları Başlat
        self.agents = {
            "news": NewsAgent("news_agent", config),
            "technical": TechnicalAgent("technical_agent", config),
            "social": SocialMediaAgent("social_media_agent", config),
            "macro": MacroAgent("macro_agent", config)
        }
        
        self.tickers = config.get("market", {}).get("tickers", [])

    def run_analysis(self) -> Dict[str, Any]:
        """
        Konfigürasyondaki tüm semboller (tickers) için tam analiz döngüsünü çalıştırır.
        """
        self.logger.info("Analiz döngüsü başlatılıyor...")
        
        # Makro veriyi sadece bir kez çek (tüm hisseler için ortak)
        macro_data = self.data_loader.load_macro_data()
        macro_result = self.agents["macro"].analyze(macro_data)
        
        results = {}
        
        for ticker in self.tickers:
            self.logger.info(f"{ticker} analiz ediliyor...")
            ticker_result = self._analyze_single_ticker(ticker, macro_result)
            results[ticker] = ticker_result
            
        return results

    def _analyze_single_ticker(self, ticker: str, macro_result: Dict) -> Dict[str, Any]:
        """
        Tek bir varlık için tüm ajanları paralel çalıştırır.
        """
        # Verileri hazırla
        market_data = self.data_loader.load_market_data(ticker)
        news_data = self.data_loader.load_news_data(ticker)
        social_data = self.data_loader.load_social_media_data(ticker)
        
        # Ajan analizleri (Paralel çalıştırılabilir, şimdilik sıralı yapıyoruz netlik için)
        # Teknik Analiz
        tech_res = self.agents["technical"].analyze(market_data)
        # Haber Analizi
        news_res = self.agents["news"].analyze(news_data)
        # Sosyal Medya Analizi
        social_res = self.agents["social"].analyze(social_data)
        
        # Sonuçları topla
        agent_outputs = {
            "technical": tech_res,
            "news": news_res,
            "social": social_res,
            "macro": macro_result
        }
        
        # Sonuçları Birleştir (Consensus)
        consensus = self._aggregate_results(agent_outputs)
        
        # Belirsizliği Hesapla
        uncertainty = self.bayesian_net.calculate_uncertainty(agent_outputs)
        
        return {
            "ticker": ticker,
            "timestamp": datetime.now().isoformat(),
            "consensus": consensus,
            "uncertainty": uncertainty,
            "agent_details": agent_outputs
        }

    def _aggregate_results(self, agent_outputs: Dict[str, Dict]) -> Dict[str, Any]:
        """
        Ajanların sentiment skorlarını, ağırlıklarına göre birleştirir.
        Weighted Average (Ağırlıklı Ortalama) yöntemi kullanılır.
        """
        total_weight = 0.0
        weighted_sentiment = 0.0
        total_confidence = 0.0
        
        for agent_name, output in agent_outputs.items():
            agent = self.agents[agent_name]
            sentiment = output.get("sentiment", 0.0)
            confidence = output.get("confidence", 0.0)
            
            # Ağırlık = Ajanın Sabit Ağırlığı * O anki Güven Skoru
            # Yani ajan kendinden emin değilse, oylamadaki etkisi azalır.
            effective_weight = agent.weight * confidence
            
            weighted_sentiment += sentiment * effective_weight
            total_weight += effective_weight
            total_confidence += confidence

        # 0'a bölme hatasını önle
        final_sentiment = weighted_sentiment / total_weight if total_weight > 0 else 0.0
        avg_confidence = total_confidence / len(agent_outputs)
        
        # Karar Mekanizması
        action = "HOLD"
        if final_sentiment > 0.5 and avg_confidence > 0.6:
            action = "BUY"
        elif final_sentiment < -0.5 and avg_confidence > 0.6:
            action = "SELL"
            
        return {
            "market_sentiment": final_sentiment,
            "confidence": avg_confidence,
            "action": action
        }