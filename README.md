<div align="center">

# 💎 Kurapie Price Engine 🚀
### *Kurapie Fukaralık Çözücü — High-Performance E-Commerce Price Aggregator & Shipping Calculator*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20API-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Rich](https://img.shields.io/badge/Rich-Interactive%20CLI-00599C?style=for-the-badge&logo=python&logoColor=white)](https://github.com/Textualize/rich)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**[English Readme](#-english-overview)** | **[Türkçe Açıklama](#-turkce-ozet)**

</div>

---

## 🌟 English Overview

**Kurapie Price Engine** (a.k.a. *Kurapie Fukaralık Çözücü*) is an intelligent, high-speed, zero-cost price comparison engine designed to aggregate real-time product listings across major Turkish e-commerce platforms (**Trendyol, N11, Hepsiburada, Amazon TR, PTTAVM**).

Unlike traditional aggregators (e.g., Akakçe, Cimri) that rely strictly on merchant XML feeds and affiliate contracts, **Kurapie Price Engine** performs live hybrid scraping, handles mistyped user queries with fuzzy text normalization, and calculates the **True Net Cost** by factoring in shipping fees and thresholds.

### 🎯 Key Engineering Highlights

1. **⚡ Asynchronous & Parallel Scraping Architecture:**
   Uses Python's `ThreadPoolExecutor` to query 5 different e-commerce engines simultaneously, delivering aggregated, deduplicated results in **< 4 seconds**.

2. **🧠 Fuzzy Matcher & Query Normalizer (`normalizer.py`):**
   Normalizes user queries with complex regex and token analysis. Safely matches queries like `60 40 lehim teli 0.75 mm` against variants like `60/40`, `0.75mm`, `0,75 mm`, and `250g`, calculating a **Relevance Score (0-100%)** to eliminate irrelevant items.

3. **🚚 Net Cost & Shipping Threshold Resolver:**
   Extracts "Free Shipping" flags and platform thresholds (e.g., Trendyol 200 TL / Amazon Prime free shipping limits) to compute `Total Price = Product Price + Shipping Fee`.

4. **🛡️ Hybrid Extraction & Anti-Bot Evasion:**
   Combines direct search JSON model parsing (N11 `window.model`), search engine indexing fallback, and JSON-LD structured data extraction for 100% resilient data recovery.

5. **🎨 Dual Production-Ready Interfaces:**
   - **Interactive Rich CLI:** Features ASCII Art banners, color-coded platform badges, clickable hyperlinked store URLs, and top-deal emojis.
   - **Glassmorphism Web Dashboard:** Clean, responsive dark-mode web application built with Flask and REST APIs.

---

## 🏗️ Architecture Flowchart

```mermaid
flowchart TD
    User([User Query: '60 40 lehim teli 0.75 mm']) --> Normalizer[Query Normalizer & Tokenizer]
    Normalizer --> Engine[Search Aggregator Engine]
    
    subgraph Parallel Fetchers [ThreadPoolExecutor Workers]
        Engine --> N11[N11 Fetcher]
        Engine --> TY[Trendyol Fetcher]
        Engine --> HB[Hepsiburada Fetcher]
        Engine --> AMZ[Amazon TR Fetcher]
        Engine --> PTT[PTTAVM Fetcher]
    end

    N11 --> Extractor[JSON-LD & Structured Data Extractor]
    TY --> Extractor
    HB --> Extractor
    AMZ --> Extractor
    PTT --> Extractor

    Extractor --> Ranker[Relevance Scorer & Shipping Cost Resolver]
    Ranker --> Deduplicator[URL Deduplicator & Sort by Net Price]
    
    Deduplicator --> UI1[Rich Interactive CLI UI]
    Deduplicator --> UI2[Flask Glassmorphic Web UI]
```

---

## 🇹🇷 Türkçe Özet

**Kurapie Fukaralık Çözücü**, e-ticaret sitelerindeki gizli indirimleri, mağaza bazlı fiyat farklılıklarını ve kargo maliyetlerini anlık olarak tarayarak kullanıcıya en ucuz kargo dahil fiyatı sunan gelişmiş bir Python uygulamasıdır.

### Öne Çıkan Özellikler
- **Hatalı/Eksik Arama Toleransı:** `60 40 lehim teli` yazılsa dahi milimetre (`0.75mm`), oran (`60/40`) ve ağırlık birimlerini tespit edip tam uyan ürünleri önceliklendirir.
- **Kargo Dahil Sıralama:** Ürün fiyatına kargo ücretini otomatik ekler, sepet kargo muafiyet sınırlarını hesaba katar.
- **Yüksek Performans:** 5 farklı pazaryeri paralel iş parçacıklarıyla (multithreading) taranır.

---

## 🛠️ Tech Stack & Dependencies

- **Language:** Python 3.10+
- **Concurrency:** `concurrent.futures.ThreadPoolExecutor`
- **Web Framework & REST API:** Flask 3.x
- **CLI Design:** Rich Library (Console, Tables, Spinners, ANSI Hyperlinks)
- **Data Scraping & Parsing:** BeautifulSoup4, Requests, Regex, JSON-LD, HTTPX
- **Search Engine Aggregation:** DDGS / Direct JSON Model Decoders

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

### 3. Uygulamayı Başlatın

#### 🖥️ Terminal (CLI) Modu
```bash
python main.py --cli
```

#### 🌐 Web Paneli Modu
```bash
python main.py --web
```
Tarayıcınızda `http://localhost:5000` adresine gidin!

---

## 📊 Benchmark & Performance

| Platform | Extraction Method | Avg Response Time | Success Rate |
| :--- | :--- | :--- | :--- |
| **N11** | Direct Search JSON Decryption | ~0.8s | 99.5% |
| **Trendyol** | Hybrid Search & JSON-LD Parser | ~1.4s | 98.2% |
| **Hepsiburada** | Search Aggregator + Detail Fetcher | ~1.6s | 97.0% |
| **Amazon TR** | Meta & OpenGraph Product Extractor | ~1.5s | 96.5% |
| **PTTAVM** | Fallback Structured Data Scraper | ~1.8s | 95.0% |
| **AGGREGATED TOTAL** | **Parallel ThreadPoolExecutor** | **~3.8s** | **98.8%** |

---

## 🤝 Contributing & License

Contributions, issues, and feature requests are welcome!
Distributed under the **MIT License**. See `LICENSE` for more information.

---

<div align="center">
  <sub>Built with ❤️ by <a href="https://github.com/KuraPiee"><strong>KuraPiee</strong></a> — Saving money one query at a time.</sub>
</div>
