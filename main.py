import argparse
import json
import logging
import sys
import os
from typing import Dict, Any

# Proje dizinini path'e ekle (Gerekirse)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from coordinator.coordinator import Coordinator
from visualization.dashboard import create_dashboard_app

# Loglama Ayarları
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("Main")

def load_config(config_path: str = "config.json") -> Dict[str, Any]:
    """Konfigürasyon dosyasını yükler."""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Config dosyası bulunamadı: {config_path}")
        sys.exit(1)

def print_text_report(results: Dict[str, Any]):
    """Sonuçları terminale şık bir şekilde basar."""
    print("\n" + "="*50)
    print(f"{'SENTIMENTSWARM ANALİZ RAPORU':^50}")
    print("="*50 + "\n")

    for ticker, data in results.items():
        consensus = data['consensus']
        uncertainty = data['uncertainty']
        
        print(f"--- {ticker} ---")
        print(f"Tavsiye: {consensus['action']} (Sentiment: {consensus['market_sentiment']:.2f})")
        print(f"Güven Skoru: {consensus['confidence']:.2f}")
        print(f"Belirsizlik (Uncertainty): {uncertainty:.2f}")
        
        print("\nAjan Detayları:")
        details = data['agent_details']
        print(f"  • Haberler: {details['news']['sentiment']:.2f} (Güven: {details['news']['confidence']:.2f})")
        print(f"  • Teknik:   {details['technical']['sentiment']:.2f} (Güven: {details['technical']['confidence']:.2f})")
        print(f"  • Sosyal:   {details['social']['sentiment']:.2f} (Güven: {details['social']['confidence']:.2f})")
        print(f"  • Makro:    {details['macro']['sentiment']:.2f}")
        print("-" * 30 + "\n")

def main():
    parser = argparse.ArgumentParser(description="SentimentSwarm Finansal Analiz Sistemi")
    parser.add_argument("--demo", action="store_true", help="Demo verileriyle çalıştır")
    parser.add_argument("--dashboard", action="store_true", help="Web arayüzünü başlat")
    args = parser.parse_args()

    # 1. Ayarları Yükle
    config = load_config()
    
    # Komut satırı argümanı config dosyasını ezsin
    if args.demo:
        config["system"]["demo_mode"] = True
        logger.info("Demo modu aktif edildi.")

    # 2. Sistemi Başlat
    try:
        coordinator = Coordinator(config)
    except Exception as e:
        logger.critical(f"Sistem başlatılamadı: {e}")
        sys.exit(1)

    # 3. Çalışma Modu Seçimi
    if args.dashboard:
        logger.info("Dashboard başlatılıyor... (http://127.0.0.1:8050/)")
        # Dashboard uygulamasını oluştur ve başlat
        # Not: Dashboard kendi içinde periyodik olarak coordinator.run_analysis() çağıracak
        app = create_dashboard_app(coordinator)
        app.run(debug=True)
    else:
        # Tek seferlik analiz yap ve terminale bas
        logger.info("Analiz başlatılıyor...")
        results = coordinator.run_analysis()
        print_text_report(results)

if __name__ == "__main__":
    main()