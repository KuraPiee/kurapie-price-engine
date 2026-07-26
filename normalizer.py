import re
from typing import List, Dict, Any

class QueryNormalizer:
    """
    Kullanıcının girdiği arama terimlerini normalize eder,
    gerekli varyasyonları üretir ve bulunan ürün başlığı ile arama terimi arasındaki
    benzerlik (fuzzy match) skorunu hesaplar.
    """

    @staticmethod
    def normalize_text(text: str) -> str:
        """Metindeki özel karakterleri ve Türkçe harfleri küçültüp düzeltir."""
        if not text:
            return ""
        text = text.lower().strip()
        # Türkçe karakter dönüşümleri
        tr_map = str.maketrans("iışğüöçIİŞĞÜÖÇ", "isguoecisguoec")
        text = text.translate(tr_map)
        
        # 60 40 -> 60/40 varyasyonu
        text = re.sub(r'(\d+)\s+(\d+)', r'\g<1>/\g<2>', text)
        
        # 0.75 mm / 0,75mm -> 0.75mm standartlaştırma
        text = re.sub(r'(\d+)[,\.](\d+)\s*(mm|gr|g|grm|m)', r'\g<1>.\g<2>\g<3>', text)
        text = re.sub(r'(\d+)\s*(mm|gr|g|grm|m)', r'\g<1>\g<2>', text)
        
        return text

    @staticmethod
    def extract_key_tokens(query: str) -> Dict[str, Any]:
        """Arama teriminden kritik ölçüleri (mm, gr, oran) çıkarır."""
        norm_query = QueryNormalizer.normalize_text(query)
        
        # Oran tespiti (Örn: 60/40)
        ratio_match = re.search(r'(\d+/\d+)', norm_query)
        ratio = ratio_match.group(1) if ratio_match else None
        
        # Kalınlık / Ölçü tespiti (Örn: 0.75mm, 1mm, 1.2mm)
        mm_match = re.search(r'(\d+(?:\.\d+)?)\s*mm', norm_query)
        mm = mm_match.group(1) if mm_match else None
        
        # Ağırlık tespiti (Örn: 250gr, 500g, 100gr)
        weight_match = re.search(r'(\d+)\s*(?:gr|g)', norm_query)
        weight = weight_match.group(1) if weight_match else None
        
        # Geriye kalan kelimeler
        words = [w for w in re.findall(r'\b[a-z0-9]+\b', norm_query) if w not in ['lehim', 'teli', 'tel', 'havya']]
        
        return {
            'ratio': ratio,
            'mm': mm,
            'weight': weight,
            'keywords': words,
            'raw_normalized': norm_query
        }

    @staticmethod
    def calculate_relevance_score(user_query: str, product_title: str) -> float:
        """
        Ürün başlığının kullanıcının aradığı ürünle ne kadar uyuştuğunu skorlar (0.0 - 100.0).
        """
        query_info = QueryNormalizer.extract_key_tokens(user_query)
        title_norm = QueryNormalizer.normalize_text(product_title)
        
        score = 50.0 # Taban puan
        
        # 1. Oran kontrolü (Örn: 60/40)
        if query_info['ratio']:
            if query_info['ratio'] in title_norm or query_info['ratio'].replace('/', ' ') in title_norm:
                score += 25.0
            else:
                score -= 15.0
                
        # 2. Kalınlık kontrolü (Örn: 0.75mm vs 1mm)
        if query_info['mm']:
            target_mm = query_info['mm']
            mm_patterns = [target_mm + 'mm', target_mm.replace('.', ',') + 'mm', target_mm]
            if any(p in title_norm for p in mm_patterns):
                score += 25.0
            else:
                other_mm = re.search(r'(\d+(?:[\.,]\d+)?)\s*mm', title_norm)
                if other_mm and other_mm.group(1).replace(',', '.') != target_mm:
                    score -= 30.0

        # 3. Kelime eşleşmeleri
        for word in query_info['keywords']:
            if word in title_norm:
                score += 10.0
                
        return max(0.0, min(100.0, score))
