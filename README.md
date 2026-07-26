<div align="center">

# 💎 Kurapie Price Engine v2.0 🚀
### *Kurapie Fukaralık Çözücü — High-Performance E-Commerce Price Aggregator, Chrome Extension & Shipping Calculator*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20API-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Rich](https://img.shields.io/badge/Rich-Interactive%20CLI-00599C?style=for-the-badge&logo=python&logoColor=white)](https://github.com/Textualize/rich)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
[![Chrome Extension](https://img.shields.io/badge/Chrome-Extension%20v2.0-4285F4?style=for-the-badge&logo=googlechrome&logoColor=white)](extension/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**[English Readme](#-english-overview)** | **[Türkçe Açıklama](#-turkce-ozet)**

</div>

---

## 🌟 English Overview

**Kurapie Price Engine v2.0** (a.k.a. *Kurapie Fukaralık Çözücü*) is an intelligent, high-speed, zero-cost price comparison engine and browser extension system designed to aggregate real-time product listings across major Turkish e-commerce platforms (**Trendyol, N11, Hepsiburada, Amazon TR, PTTAVM**).

Unlike traditional aggregators (e.g., Akakçe, Cimri) that rely strictly on merchant XML feeds, **Kurapie Price Engine** performs live hybrid scraping, handles mistyped user queries with fuzzy text normalization, tracks historical prices using **SQLite**, detects hidden **Cart Discounts**, and provides a live **Manifest V3 Chrome Extension** for on-the-fly deal alerts!

### 🎯 Key Engineering Highlights

1. **⚡ Asynchronous & Parallel Scraping Architecture:**
   Uses Python's `ThreadPoolExecutor` to query 5 different e-commerce engines simultaneously in **< 4 seconds**.

2. **🧠 Fuzzy Matcher & Query Normalizer (`normalizer.py`):**
   Normalizes user queries (`60 40`, `0.75mm`, `250g`), calculating a **Relevance Score (0-100%)** to eliminate irrelevant items.

3. **🛒 Cart Discount & Coupon Resolver:**
   Detects hidden cart promotional badges (e.g., *"Sepette %10 İndirim"*, *"Sepette 450 TL"*) to calculate **True Net Price = Product Price - Cart Discount + Shipping Fee**.

4. **🧩 Manifest V3 Chrome Extension (`extension/`):**
   Displays a non-intrusive floating widget on e-commerce product pages: *"💡 Kurapie: This product is 45 TL cheaper on N11 (Shipping included)!"*

5. **📜 Persistent Price Tracking & SQLite Database (`db.py`):**
   Stores queries and product pricing history, flagging products with an **"All-time Lowest Price 🔥"** badge.

6. **⚙️ Interactive CLI Settings & History Menu:**
   Press `s` or type `settings` in CLI to configure default shipping limits, platform preferences, or `h` for search history.

7. **🐳 Docker & Docker-Compose Ready:**
   One-command containerization for instant deployment.

---

## 🏗️ Architecture Flowchart

```mermaid
flowchart TD
    User([User Query / Chrome Extension]) --> Normalizer[Query Normalizer & Tokenizer]
    Normalizer --> Engine[Search Aggregator Engine]
    
    subgraph Parallel Fetchers [ThreadPoolExecutor Workers]
        Engine --> N11[N11 Fetcher]
        Engine --> TY[Trendyol Fetcher]
        Engine --> HB[Hepsiburada Fetcher]
        Engine --> AMZ[Amazon TR Fetcher]
        Engine --> PTT[PTTAVM Fetcher]
    end

    N11 --> Extractor[JSON-LD & Cart Discount Extractor]
    TY --> Extractor
    HB --> Extractor
    AMZ --> Extractor
    PTT --> Extractor

    Extractor --> Ranker[Relevance Scorer & Shipping Cost Resolver]
    Ranker --> DB[(SQLite kurapie_history.db)]
    
    DB --> UI1[Rich Interactive CLI UI]
    DB --> UI2[Flask Glassmorphic Web UI]
    DB --> Extension[Chrome Extension Floating Widget]
```

---

## 🇹🇷 Türkçe Özet

**Kurapie Fukaralık Çözücü v2.0**, e-ticaret sitelerindeki gizli indirimleri, sepette düşen fırsatları ve kargo maliyetlerini anlık olarak tarayarak kullanıcıya en ucuz kargo dahil fiyatı sunan gelişmiş bir Python uygulaması ve Chrome eklentisidir.

### Öne Çıkan Özellikler
- **Chrome Eklentisi:** Trendyol veya Hepsiburada'da gezerken sağ altta *"Kurapie: Bu ürün N11'de 45 TL daha ucuz!"* uyarısı çıkarır.
- **Sepette İndirim Tespiti:** "Sepette %10 İndirim" gibi etiketleri algılayıp net sepetteki fiyatı hesaplar.
- **SQLite Fiyat Geçmişi:** Fiyatları kaydeder ve "En Düşük Fiyat 🔥" rozetini ekler.
- **CLI Ayarlar & Geçmiş:** `s` tuşuyla ayarlar menüsünü, `h` tuşuyla geçmiş aramaları açar.
- **Docker Desteği:** `docker compose up` ile tek tıkla kurulabilir.

---

## 🚀 Quick Start

### 1. Repository'yi Klonlayın
```bash
git clone https://github.com/KuraPiee/kurapie-price-engine.git
cd kurapie-price-engine
```

### 2. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı Çalıştırın

#### 🖥️ Terminal (CLI) Modu
```bash
python main.py --cli
```
*(İpucu: Ayarlar için `s`, Geçmiş için `h` yazın!)*

#### 🌐 Web Paneli Modu
```bash
python main.py --web
```
Tarayıcınızda `http://localhost:5000` adresine gidin!

#### 🐳 Docker Modu
```bash
docker compose up -d
```

#### 🧩 Chrome Eklentisini Yükleme
1. Chrome'da `chrome://extensions` adresine gidin.
2. Sağ üstteki **"Geliştirici modu" (Developer mode)** anahtarını açın.
3. **"Paketlenmemiş öğe yükle" (Load unpacked)** butonuna tıklayıp projedeki `extension/` klasörünü seçin!

---

## 🤝 Contributing & License

Distributed under the **MIT License**. See `LICENSE` for more information.

<div align="center">
  <sub>Built with ❤️ by <a href="https://github.com/KuraPiee"><strong>KuraPiee</strong></a> — Saving money one query at a time.</sub>
</div>
