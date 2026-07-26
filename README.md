# 💰 Kurapie Fukaralık Çözücü v1.0

> **Trendyol, Hepsiburada, Amazon TR, N11 ve PTTAVM** üzerinden kargo dahil net en ucuz fiyatları saniyeler içinde bulan, hatalı arama toleranslı (**Fuzzy Search**) sıfır maliyetli fiyat karşılaştırma uygulaması.

---

## 🔥 Neden Var?

Akakçe veya Cimri gibi siteler sadece anlaşmalı oldukları XML mağazalarını gösterir ve anlık indirimli ilanları kaçırabilir. **Kurapie Fukaralık Çözücü**:
- Anlaşma şartı olmadan tüm pazaryerlerini canlı olarak tarar.
- `60 40 lehim teli` veya `60/40 0.75mm` gibi hatalı/farklı aramalarda akıllı metin analizi ile doğru ürünü bulur.
- **Kargo Ücretlerini** (Kargo Bedava / +Ücret) fiyata ekleyip **Net Toplam Maliyete** göre sıralar.

---

## ⚡ Özellikler

- 🎨 **Çift Arayüz:** Hem renkli tıklanabilir linkli **CLI (Terminal)** arayüzü hem de modern **Web Paneli**.
- 🚀 **Eşzamanlı Tarama (`ThreadPoolExecutor`):** 5 pazaryeri aynı anda ~4 saniyede taranır.
- 🎯 **Esnek Uyum Skoru (Fuzzy Matching):** mm, gr, oran ve ölçü varyasyonlarını tespit eder.
- 🔗 **Tıklanabilir Linkler:** Terminalde Ctrl+Tıklama ile doğrudan mağaza sayfasına yönlendirir.

---

## 📦 Kurulum

```bash
git clone https://github.com/KULLANICI_ADI/kurapie-fukaralik-cozucu.git
cd kurapie-fukaralik-cozucu

# Bağımlılıkları yükleyin
pip install -r requirements.txt
```

---

## 🚀 Çalıştırma

### 1. Terminal (CLI) Arayüzü (Tavsiye Edilen)
```bash
python main.py --cli
```

### 2. Web Paneli (Tarayıcıda Görsel Panel)
```bash
python main.py --web
```
Tarayıcınızdan **`http://localhost:5000`** adresine gidin!

---

## 📜 Lisans

MIT License © 2026 Kurapie
