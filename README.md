# 💰 Kurapie Price Engine

High-performance, zero-cost e-commerce price aggregator & shipping fee calculator with intelligent fuzzy query normalization.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20UI-black.svg?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Rich](https://img.shields.io/badge/Rich-Terminal%20UI-blueviolet.svg?style=flat-square)](https://github.com/Textualize/rich)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)

---

## 📌 Overview / Genel Bakış

**Kurapie Price Engine** (Kurapie Fukaralık Çözücü), Türkiye'deki başlıca e-ticaret platformlarındaki (**Trendyol, N11, Hepsiburada, Amazon TR, PTTAVM**) ürün fiyatlarını ve kargo maliyetlerini anlık olarak eşzamanlı tarayan açık kaynaklı bir fiyat karşılaştırma motorudur.

Geleneksel karşılaştırma sitelerinden (Akakçe, Cimri vb.) farklı olarak, kargo bedava muafiyet limitlerini ve sepet kargo ücretlerini otomatik hesaplayarak kullanıcıya **Kargo Dahil Net Fiyat** sıralaması sunar. Ayrıca esnek metin eşleştirme motoru sayesinde kullanıcı hatalı veya farklı formatlarda arama yapsa bile (`60 40 lehim teli`, `0.75mm`, `250g`) doğru ürünleri tespit eder.

---

## ✨ Features / Özellikler

- 🚀 **Multithreaded Parallel Scraping:** `ThreadPoolExecutor` altyapısı sayesinde 5 farklı pazaryeri aynı anda taranır ve canlı sonuçlar **~3-4 saniyede** toplanır.
- 🧠 **Fuzzy Search & Query Normalizer:** regex ve kelime analizi ile `60 40` <-> `60/40`, `0.75mm` <-> `0,75 mm` dönüşümlerini yapar, alakasız ürünleri eler.
- 🚚 **True Net Cost Resolver:** Ürün fiyatına kargo ücretini ekler; platform kargo limitlerini (örn: 200 TL / 300 TL üzeri bedava) otomatik hesaba katar.
- 🖥️ **Dual Interface:** 
  - **Rich Interactive CLI:** Renkli pazaryeri rozetleri, sıralama madalyaları ve tıklanabilir ANSI bağlantıları içeren terminal paneli.
  - **Glassmorphism Web Dashboard:** Flask ile geliştirilmiş responsive karanlık mod web arayüzü.

---

## 🛠️ Tech Stack / Teknolojiler

- **Core:** Python 3.10+
- **Concurrency:** `concurrent.futures.ThreadPoolExecutor`
- **Web & API:** Flask 3.x, REST Endpoint (`/api/search`)
- **CLI Framework:** Rich (Console, Tables, Spinners, Hyperlinks)
- **Scraping & Parsing:** BeautifulSoup4, Requests, Regex, JSON-LD Structured Data

---

## 🚀 Quick Start / Hızlı Başlangıç

### 1. Requirements & Installation / Kurulum

```bash
# Repository'yi klonlayın
git clone https://github.com/KuraPiee/kurapie-price-engine.git
cd kurapie-price-engine

# Bağımlılıkları yükleyin
pip install -r requirements.txt
```

### 2. Usage / Kullanım

#### Terminal (CLI) Interface:
```bash
python main.py --cli
```

#### Web Dashboard (Localhost:5000):
```bash
python main.py --web
```
Tarayıcınızda `http://localhost:5000` adresini açarak arayüze erişebilirsiniz.

---

## 📊 Project Structure / Proje Yapısı

```text
kurapie-price-engine/
├── normalizer.py              # Query cleaning & Fuzzy relevance scoring logic
├── main.py                    # Application entry point (CLI & Web launcher)
├── cli.py                     # Rich terminal UI implementation
├── web_app.py                 # Flask web interface & REST API
├── requirements.txt           # Python dependencies
├── LICENSE                    # MIT License
└── fetchers/                  # E-commerce scraping engines
    ├── base.py                # Dataclass model for ProductResult
    ├── n11.py                 # N11 direct search fetcher
    └── search_aggregator.py   # Parallel multi-platform search executor
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
