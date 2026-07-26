from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
import requests
import json
import re
from bs4 import BeautifulSoup
from ddgs import DDGS
from normalizer import QueryNormalizer
from fetchers.base import ProductResult
from fetchers.n11 import fetch_n11_products
from db import DatabaseManager

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8'
}

def parse_product_detail(url: str, platform_name: str) -> ProductResult:
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, 'html.parser')
        
        title = None
        price = None
        cart_discount = 0.0
        
        # Sepette İndirim Tespiti
        soup_text_lower = soup.text.lower()
        if "sepette" in soup_text_lower:
            # Sepette %10 İndirim veya Sepette 100 TL İndirim tespiti
            disc_match = re.search(r'sepette\s*(?:%\s*(\d+)|(\d+(?:[\.,]\d+)?)\s*tl)', soup_text_lower)
            if disc_match:
                pct = disc_match.group(1)
                fixed_amt = disc_match.group(2)
                if pct:
                    cart_discount = float(pct) # yüzde bazlı
                elif fixed_amt:
                    cart_discount = float(fixed_amt.replace(',', '.'))
        
        # 1. JSON-LD
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    data = data[0]
                if isinstance(data, dict):
                    offers = data.get('offers', {})
                    if isinstance(offers, list):
                        offers = offers[0]
                    price_val = offers.get('price') if isinstance(offers, dict) else None
                    name_val = data.get('name')
                    if name_val and price_val:
                        title = str(name_val).strip()
                        price = float(price_val)
                        break
            except Exception:
                pass
                
        # 2. Meta tags
        if not price or not title:
            price_meta = soup.find('meta', property='product:price:amount') or soup.find('meta', property='og:price:amount')
            title_meta = soup.find('meta', property='og:title') or soup.find('title')
            if price_meta and title_meta:
                title = title_meta.get('content') or title_meta.text.strip()
                try:
                    price = float(price_meta['content'])
                except (ValueError, TypeError):
                    pass

        # 3. Regex Fallback
        if not price:
            match = re.search(r'\"sellingPrice\":\s*(\d+(?:\.\d+)?)', r.text) or re.search(r'\"discountedPrice\":\s*(\d+(?:\.\d+)?)', r.text)
            if match:
                price = float(match.group(1))

        if title and price and price > 0:
            # Sepette indirim tutarı hesaplama
            effective_price = price
            if cart_discount > 0:
                if cart_discount <= 100: # Yüzde varsay
                    effective_price = price * (1 - cart_discount / 100)
                else:
                    effective_price = max(1.0, price - cart_discount)

            free_ship = (effective_price >= 300) or ("trendyol" in platform_name.lower() and effective_price >= 200)
            ship_fee = 0.0 if free_ship else 39.90
            
            return {
                'title': title,
                'price': effective_price,
                'shipping_fee': ship_fee,
                'total_price': effective_price + ship_fee,
                'platform': platform_name,
                'url': url,
                'free_shipping': free_ship,
                'cart_discount': cart_discount
            }
    except Exception:
        pass
    return None

def fetch_platform_search(query: str, domain: str, platform_name: str) -> List[ProductResult]:
    results = []
    try:
        ddg = DDGS()
        search_query = f"site:{domain} {query}"
        raw_res = list(ddg.text(search_query, max_results=6))
        
        target_urls = []
        for r in raw_res:
            href = r.get('href', '')
            if href and any(k in href for k in ['/urun/', '-p-', '/dp/', '/p-']):
                target_urls.append(href)
                
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_url = {executor.submit(parse_product_detail, url, platform_name): url for url in target_urls}
            for future in as_completed(future_to_url):
                res = future.result()
                if res:
                    score = QueryNormalizer.calculate_relevance_score(query, res['title'])
                    if score >= 30.0:
                        results.append(ProductResult(
                            title=res['title'],
                            price=res['price'],
                            shipping_fee=res['shipping_fee'],
                            total_price=res['total_price'],
                            platform=platform_name,
                            url=res['url'],
                            relevance_score=score,
                            free_shipping=res['free_shipping'],
                            cart_discount=res.get('cart_discount', 0.0)
                        ))
    except Exception as e:
        print(f"[{platform_name}] Aggregator Error: {e}")
    return results

class SearchAggregator:
    @staticmethod
    def search_all(query: str, save_to_db: bool = True) -> List[ProductResult]:
        """Tüm e-ticaret sitelerinden eşzamanlı olarak ürünleri çeker ve sıralar."""
        all_results: List[ProductResult] = []
        
        platforms = [
            ("n11", lambda: fetch_n11_products(query)),
            ("trendyol", lambda: fetch_platform_search(query, "trendyol.com", "Trendyol")),
            ("hepsiburada", lambda: fetch_platform_search(query, "hepsiburada.com", "Hepsiburada")),
            ("amazon", lambda: fetch_platform_search(query, "amazon.com.tr", "Amazon TR")),
            ("pttavm", lambda: fetch_platform_search(query, "pttavm.com", "PTTAVM"))
        ]
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_map = {executor.submit(func): name for name, func in platforms}
            for future in as_completed(future_map):
                p_name = future_map[future]
                try:
                    res = future.result()
                    if res:
                        all_results.extend(res)
                except Exception as err:
                    print(f"Error fetching platform {p_name}: {err}")
                    
        # Duplicate URL temizliği
        seen_urls = set()
        unique_results = []
        for item in all_results:
            if item.url not in seen_urls:
                seen_urls.add(item.url)
                
                # En düşük fiyat kontrolü (DB bazlı)
                item.is_lowest_price = DatabaseManager.is_all_time_lowest_price(item.title, item.total_price)
                unique_results.append(item)
                
        # Toplam Fiyata (Kargo dahil) ve Uyum Skoruna göre akıllı sıralama
        unique_results.sort(key=lambda x: (-x.relevance_score, x.total_price))
        
        # SQLite DB'ye kaydet
        if save_to_db and unique_results:
            DatabaseManager.save_search_results(query, unique_results)

        return unique_results
