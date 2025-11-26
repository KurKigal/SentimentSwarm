# SentimentSwarm: Çoklu-Ajan (Multi-Agent) Finansal Piyasa Analiz Sistemi

SentimentSwarm, finansal piyasaları farklı açılardan analiz eden özelleşmiş yapay zeka ajanlarından oluşan işbirlikçi bir sistemdir. Haberler, teknik analiz, sosyal medya duyarlılığı ve makroekonomik verileri birleştirerek piyasa yönü hakkında tahminlerde bulunur ve bu tahminlerin belirsizlik seviyesini *Bayesyan ağlar* kullanarak ölçer.

> **Not:** Projeyi çalıştırdıktan sonra dashboard ekran görüntüsünü buraya ekleyebilirsiniz.

---

## ⚠️ Önemli Uyarı: Demo Sürümü

Bu proje şu anda **Konsept Kanıtı (Proof of Concept)** aşamasındadır ve varsayılan olarak **Demo Modunda** çalışır.

### 🧪 Sentetik Veri
Kullanılan piyasa verileri, haberler ve sosyal medya içerikleri **DataLoader** tarafından rastgele ancak tutarlı bir şekilde üretilmektedir.

### 🔌 API Gerektirmez
Gerçek zamanlı borsa verisi veya API bağlantısı gerektirmez; hemen indirip çalıştırabilirsiniz.

### 🚫 Yatırım Tavsiyesi Değildir
Bu yazılım eğitim ve araştırma amaçlıdır.

---

## 🚀 Özellikler

Sistem, dört farklı “uzman” ajanın bir koordinatör yönetiminde çalışması prensibine dayanır:

### 📰 News Agent (Haber Ajanı)
Finansal haber başlıklarını tarar ve NLP yöntemleriyle piyasa üzerindeki etkisini ölçer.

### 📈 Technical Agent (Teknik Analiz Ajanı)
Fiyat grafiklerini inceler; RSI ve SMA kullanarak trend analizi yapar.

### 🐦 Social Media Agent (Sosyal Medya Ajanı)
Sosyal platformlardaki yatırımcı duyarlılığını ve hype seviyesini analiz eder.

### 🌍 Macro Agent (Makroekonomi Ajanı)
Faiz oranları, enflasyon ve büyüme verilerini yorumlayarak ekonomik iklimi değerlendirir.

---

## Diğer Temel Yetenekler

- **Koordinatör (Orkestra Şefi):** Ajanlardan gelen sinyalleri ağırlıklandırarak tek bir **AL / SAT / TUT** kararı oluşturur.
- **Bayesian Network:** Ajanlar arasındaki anlaşmazlık düzeyini matematiksel olarak ölçer.
- **İnteraktif Dashboard:** Analiz sonuçlarını görselleştiren web arayüzü.

---

## 🛠️ Kurulum

### 1. Depoyu klonlayın

```bash
git clone https://github.com/kullaniciadi/sentimentswarm.git
cd sentimentswarm
```

### 2. Gerekli paketleri yükleyin

```bash
pip install -r requirements.txt
# Eğer requirements.txt yoksa:
pip install pandas numpy dash plotly
```

---

## 🖥️ Kullanım

Sistemi iki farklı modda çalıştırabilirsiniz:

### 1. Dashboard Modu (Önerilen)

```bash
python main.py --demo --dashboard
```

Tarayıcınızda şu adresi açın:

```
http://127.0.0.1:8050/
```

### 2. Terminal Modu (Hızlı Analiz)

```bash
python main.py --demo
```

---

## 📂 Proje Yapısı

```plaintext
SentimentSwarm/
├── agents/                 # Uzman Ajanlar (News, Technical, Social, Macro)
├── coordinator/            # Karar Mekanizması ve Bayesyan Ağ
├── data/                   # Veri Yükleyici ve Sentetik Veri Üretici
├── visualization/          # Dash/Plotly Web Arayüzü
├── models/                 # İleri Seviye Modeller (Taslak)
├── tests/                  # Birim Testleri
├── config.json             # Sistem Ayarları
└── main.py                 # Başlatıcı
```

---

## 📄 Lisans

Bu proje **MIT Lisansı** ile lisanslanmıştır.
