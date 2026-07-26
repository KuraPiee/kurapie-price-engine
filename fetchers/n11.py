import requests
import json
from normalizer import QueryNormalizer
from fetchers.base import ProductResult

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8'
}

def fetch_n11_products(query: str):
    results = []
    try:
        norm_query = query.replace(' ', '+')
        url = f"https://www.n11.com/arama?q={norm_query}"
        r = requests.get(url, headers=headers, timeout=8)
        
        idx = r.text.find('window.model =')
        if idx != -1:
            sub = r.text[idx + len('window.model ='):]
            start_brace = sub.find('{')
            brace_count = 0
            end_idx = 0
            for i, ch in enumerate(sub[start_brace:]):
                if ch == '{':
                    brace_count += 1
                elif ch == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_idx = start_brace + i + 1
                        break
            
            json_body = sub[start_brace:end_idx]
            data = json.loads(json_body)
            
            def find_products(obj):
                if isinstance(obj, dict):
                    if 'id' in obj and ('title' in obj or 'name' in obj) and ('price' in obj or 'displayPrice' in obj):
                        return [obj]
                    res = []
                    for v in obj.values():
                        res.extend(find_products(v))
                    return res
                elif isinstance(obj, list):
                    res = []
                    for item in obj:
                        res.extend(find_products(item))
                    return res
                return []

            found_items = find_products(data)
            seen_urls = set()
            
            for item in found_items:
                title = item.get('title') or item.get('name')
                price_val = item.get('price') or item.get('displayPrice') or item.get('lowPrice')
                rel_url = item.get('url', '')
                if not title or not price_val:
                    continue
                    
                prod_url = "https://www.n11.com" + rel_url if rel_url.startswith('/') else rel_url
                if prod_url in seen_urls:
                    continue
                seen_urls.add(prod_url)
                
                try:
                    price = float(str(price_val).replace(',', '.'))
                except ValueError:
                    continue
                
                free_ship = item.get('freeShipping', False)
                shipping_fee = 0.0 if free_ship or price >= 300 else 39.90
                
                score = QueryNormalizer.calculate_relevance_score(query, title)
                if score >= 35.0:
                    results.append(ProductResult(
                        title=title,
                        price=price,
                        shipping_fee=shipping_fee,
                        total_price=price + shipping_fee,
                        platform="N11",
                        url=prod_url,
                        image_url=item.get('images', [{}])[0].get('url') if isinstance(item.get('images'), list) and item.get('images') else None,
                        seller=item.get('sellerName', 'N11 Satıcısı'),
                        rating=float(item.get('rating', 0.0) or 0.0),
                        relevance_score=score,
                        free_shipping=free_ship or price >= 300
                    ))
    except Exception as e:
        print(f"N11 Fetcher error: {e}")
    return results
