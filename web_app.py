import os
import time
from flask import Flask, render_template_string, request, jsonify
from fetchers.search_aggregator import SearchAggregator
from db import DatabaseManager
from settings import SettingsManager

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kurapie Fukaralık Çözücü v2.0 | Kargo Dahil En Ucuz Bulucu</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-dark: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --border-color: rgba(255, 255, 255, 0.1);
            --accent-blue: #38bdf8;
            --accent-green: #22c55e;
            --accent-purple: #a855f7;
            --accent-yellow: #eab308;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }

        body {
            background-color: var(--bg-dark);
            background-image: 
                radial-gradient(at 0% 0%, rgba(56, 189, 248, 0.12) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(168, 85, 247, 0.12) 0px, transparent 50%);
            color: var(--text-main);
            min-height: 100vh;
            padding: 2rem 1rem;
        }

        .container { max-width: 1200px; margin: 0 auto; }

        header { text-align: center; margin-bottom: 2rem; }
        header h1 {
            font-size: 2.6rem; font-weight: 800;
            background: linear-gradient(135deg, #38bdf8, #818cf8, #c084fc);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        header p { color: var(--text-muted); font-size: 1.05rem; }

        .nav-tabs {
            display: flex; justify-content: center; gap: 1rem; margin-bottom: 1.5rem;
        }

        .tab-btn {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: var(--text-muted);
            padding: 0.6rem 1.4rem; border-radius: 20px;
            cursor: pointer; font-weight: 600; font-size: 0.9rem;
            transition: all 0.2s ease;
        }

        .tab-btn.active {
            background: var(--accent-blue); color: #0f172a; border-color: var(--accent-blue);
        }

        .search-box {
            background: var(--card-bg); backdrop-filter: blur(16px);
            border: 1px solid var(--border-color); border-radius: 16px;
            padding: 1.25rem; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.4);
            margin-bottom: 2rem; display: flex; gap: 0.75rem; flex-wrap: wrap;
        }

        .search-box input {
            flex: 1; min-width: 280px; background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--border-color); border-radius: 10px;
            padding: 0.9rem 1.2rem; color: #fff; font-size: 1rem; outline: none;
            transition: all 0.2s ease;
        }

        .search-box input:focus {
            border-color: var(--accent-blue); box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.2);
        }

        .search-box button {
            background: linear-gradient(135deg, #0284c7, #2563eb);
            color: white; border: none; border-radius: 10px;
            padding: 0.9rem 1.8rem; font-weight: 600; font-size: 1rem;
            cursor: pointer; transition: transform 0.1s ease, filter 0.2s ease;
        }

        .search-box button:hover { filter: brightness(1.1); transform: translateY(-1px); }

        .examples { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.5rem; align-items: center; width: 100%; }
        .examples span { color: var(--text-muted); font-size: 0.85rem; }
        .chip {
            background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px; padding: 0.25rem 0.75rem; font-size: 0.8rem;
            color: var(--accent-blue); cursor: pointer; transition: background 0.2s ease;
        }
        .chip:hover { background: rgba(56, 189, 248, 0.15); }

        .status-bar {
            display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 1.5rem; color: var(--text-muted); font-size: 0.95rem;
        }

        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 1.25rem; }

        .card {
            background: var(--card-bg); backdrop-filter: blur(12px);
            border: 1px solid var(--border-color); border-radius: 14px;
            padding: 1.25rem; display: flex; flex-direction: column;
            justify-content: space-between; transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .card:hover { transform: translateY(-3px); border-color: rgba(56, 189, 248, 0.4); }

        .card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; }

        .platform-badge {
            padding: 0.25rem 0.6rem; border-radius: 6px; font-size: 0.75rem;
            font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;
        }
        .badge-n11 { background: #e11d48; color: #fff; }
        .badge-trendyol { background: #f97316; color: #fff; }
        .badge-hepsiburada { background: #ea580c; color: #fff; }
        .badge-amazon { background: #eab308; color: #000; }
        .badge-pttavm { background: #0284c7; color: #fff; }

        .tag-badge {
            font-size: 0.75rem; font-weight: 700; padding: 0.2rem 0.5rem; border-radius: 6px; margin-left: 0.4rem;
        }
        .tag-cart { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
        .tag-lowest { background: rgba(234, 179, 8, 0.2); color: #fde047; border: 1px solid rgba(234, 179, 8, 0.4); }

        .score-badge {
            background: rgba(34, 197, 94, 0.15); color: var(--accent-green);
            border: 1px solid rgba(34, 197, 94, 0.3); padding: 0.2rem 0.5rem;
            border-radius: 6px; font-size: 0.75rem; font-weight: 600;
        }

        .card-title {
            font-size: 0.95rem; font-weight: 500; line-height: 1.4; color: #f1f5f9;
            margin-bottom: 1rem; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
        }

        .price-section {
            background: rgba(15, 23, 42, 0.5); border-radius: 10px; padding: 0.85rem; margin-bottom: 1rem;
        }
        .price-row { display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 0.3rem; color: var(--text-muted); }
        .price-row.total {
            font-size: 1.15rem; font-weight: 700; color: var(--accent-green);
            border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 0.4rem; margin-top: 0.4rem; margin-bottom: 0;
        }

        .btn-buy {
            display: block; width: 100%; text-align: center;
            background: rgba(56, 189, 248, 0.12); color: var(--accent-blue);
            border: 1px solid rgba(56, 189, 248, 0.3); padding: 0.65rem;
            border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 0.9rem;
            transition: all 0.2s ease;
        }
        .btn-buy:hover { background: var(--accent-blue); color: #0f172a; }

        .loader { display: none; text-align: center; padding: 3rem 0; }
        .spinner {
            width: 45px; height: 45px; border: 4px solid rgba(255, 255, 255, 0.1);
            border-top: 4px solid var(--accent-blue); border-radius: 50%;
            animation: spin 0.9s linear infinite; margin: 0 auto 1rem;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

        .history-panel { display: none; background: var(--card-bg); border-radius: 16px; padding: 1.5rem; border: 1px solid var(--border-color); }
        .history-table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
        .history-table th, .history-table td { padding: 0.8rem; text-align: left; border-bottom: 1px solid var(--border-color); }
        .history-table th { color: var(--accent-blue); font-weight: 600; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>💰 Kurapie Fukaralık Çözücü v2.0</h1>
            <p>Hepsiburada, Trendyol, Amazon TR, N11 ve PTTAVM kargo dahil en ucuz fiyat bulucu</p>
        </header>

        <div class="nav-tabs">
            <button class="tab-btn active" onclick="switchTab('search')">🔎 Ürün Arama</button>
            <button class="tab-btn" onclick="switchTab('history')">📜 Arama & Fiyat Geçmişi</button>
        </div>

        <div id="searchView">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="Örn: 60 40 lehim teli 0.75 mm" value="60 40 lehim teli 0.75 mm">
                <button onclick="doSearch()">En Ucuzu Bul 🔥</button>
                
                <div class="examples">
                    <span>Örnek aramalar:</span>
                    <div class="chip" onclick="setQuery('60 40 lehim teli 0.75 mm')">60 40 lehim teli 0.75 mm</div>
                    <div class="chip" onclick="setQuery('soldex lehim teli 500gr')">soldex lehim teli 500gr</div>
                    <div class="chip" onclick="setQuery('prolink 60/40')">prolink 60/40</div>
                </div>
            </div>

            <div id="loader" class="loader">
                <div class="spinner"></div>
                <p style="color: var(--accent-blue);">Tüm e-ticaret siteleri eşzamanlı taranıyor ve kargo ücretleri hesaplanıyor...</p>
            </div>

            <div id="statusBar" class="status-bar" style="display: none;">
                <div id="resultCount"></div>
                <div>⚡ Kargo dahil net fiyatlar en ucuzdan en pahalıya sıralandı</div>
            </div>

            <div id="grid" class="grid"></div>
        </div>

        <div id="historyView" class="history-panel">
            <h2 style="color: var(--accent-blue); margin-bottom: 1rem;">📜 SQLite Arama & Fiyat Kayıtları</h2>
            <div id="historyContent">Yükleniyor...</div>
        </div>
    </div>

    <script>
        function switchTab(tab) {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            if (tab === 'search') {
                document.querySelectorAll('.tab-btn')[0].classList.add('active');
                document.getElementById('searchView').style.display = 'block';
                document.getElementById('historyView').style.display = 'none';
            } else {
                document.querySelectorAll('.tab-btn')[1].classList.add('active');
                document.getElementById('searchView').style.display = 'none';
                document.getElementById('historyView').style.display = 'block';
                loadHistory();
            }
        }

        function setQuery(q) {
            document.getElementById('searchInput').value = q;
            doSearch();
        }

        function getBadgeClass(platform) {
            const p = platform.toLowerCase();
            if (p.includes('n11')) return 'badge-n11';
            if (p.includes('trendyol')) return 'badge-trendyol';
            if (p.includes('hepsiburada')) return 'badge-hepsiburada';
            if (p.includes('amazon')) return 'badge-amazon';
            return 'badge-pttavm';
        }

        async function loadHistory() {
            try {
                const resp = await fetch('/api/history');
                const data = await resp.json();
                if (data.history && data.history.length > 0) {
                    let html = `<table class="history-table">
                        <thead><tr><th>#</th><th>Arama Terimi</th><th>Sonuç Sayısı</th><th>Tarih</th></tr></thead><tbody>`;
                    data.history.forEach((row, i) => {
                        html += `<tr><td>${i+1}</td><td><strong>${row.query}</strong></td><td>${row.result_count} ürün</td><td>${row.created_at}</td></tr>`;
                    });
                    html += `</tbody></table>`;
                    document.getElementById('historyContent').innerHTML = html;
                } else {
                    document.getElementById('historyContent').innerHTML = '<p>Henüz kaydedilmiş arama yok.</p>';
                }
            } catch (err) {
                document.getElementById('historyContent').innerHTML = '<p>Geçmiş yüklenirken hata oluştu.</p>';
            }
        }

        async function doSearch() {
            const query = document.getElementById('searchInput').value.trim();
            if (!query) return;

            document.getElementById('loader').style.display = 'block';
            document.getElementById('grid').innerHTML = '';
            document.getElementById('statusBar').style.display = 'none';

            try {
                const resp = await fetch('/api/search?q=' + encodeURIComponent(query));
                const data = await resp.json();
                
                document.getElementById('loader').style.display = 'none';
                
                if (data.results && data.results.length > 0) {
                    document.getElementById('statusBar').style.display = 'flex';
                    document.getElementById('resultCount').innerHTML = `✨ <strong>${data.results.length}</strong> ürün <strong>${data.elapsed}s</strong> sürede bulundu`;
                    
                    const html = data.results.map(item => `
                        <div class="card">
                            <div>
                                <div class="card-header">
                                    <div>
                                        <span class="platform-badge ${getBadgeClass(item.platform)}">${item.platform}</span>
                                        ${item.cart_discount > 0 ? '<span class="tag-badge tag-cart">🛒 Sepette İndirim!</span>' : ''}
                                        ${item.is_lowest_price ? '<span class="tag-badge tag-lowest">🔥 En Ucuz!</span>' : ''}
                                    </div>
                                    <span class="score-badge">%${Math.round(item.relevance_score)} Uyum</span>
                                </div>
                                <div class="card-title">${item.title}</div>
                            </div>
                            
                            <div>
                                <div class="price-section">
                                    <div class="price-row">
                                        <span>Ürün Fiyatı:</span>
                                        <span>${item.price.toFixed(2)} TL</span>
                                    </div>
                                    <div class="price-row">
                                        <span>Kargo:</span>
                                        <span>${item.free_shipping ? '<strong style="color: var(--accent-green)">BEDAVA</strong>' : '+' + item.shipping_fee.toFixed(2) + ' TL'}</span>
                                    </div>
                                    <div class="price-row total">
                                        <span>Net Toplam:</span>
                                        <span>${item.total_price.toFixed(2)} TL</span>
                                    </div>
                                </div>
                                <a href="${item.url}" target="_blank" class="btn-buy">Mağazaya Git & Satın Al ➔</a>
                            </div>
                        </div>
                    `).join('');
                    
                    document.getElementById('grid').innerHTML = html;
                } else {
                    document.getElementById('grid').innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: #ef4444; padding: 2rem;">Hiçbir ürün bulunamadı. Lütfen arama terimini değiştirin.</div>';
                }
            } catch (err) {
                document.getElementById('loader').style.display = 'none';
                document.getElementById('grid').innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: #ef4444; padding: 2rem;">Hata oluştu: ' + err.message + '</div>';
            }
        }

        document.getElementById('searchInput').addEventListener('keyup', function(e) {
            if (e.key === 'Enter') doSearch();
        });

        window.onload = function() { doSearch(); };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/search')
def api_search():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'results': [], 'elapsed': 0})
        
    start_time = time.time()
    results = SearchAggregator.search_all(query)
    elapsed = round(time.time() - start_time, 2)
    
    return jsonify({
        'results': [r.to_dict() for r in results],
        'elapsed': elapsed
    })

@app.route('/api/history')
def api_history():
    recent = DatabaseManager.get_recent_searches(15)
    return jsonify({'history': recent})

@app.route('/api/settings', methods=['GET', 'POST'])
def api_settings():
    if request.method == 'POST':
        data = request.json or {}
        for k, v in data.items():
            SettingsManager.update_key(k, v)
        return jsonify({'status': 'ok'})
    return jsonify(SettingsManager.load_config())

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    print(f"\n🚀 Kurapie Fukaralık Çözücü v2.0 Web Paneli Başlatılıyor!")
    print(f"👉 Tarayıcıdan açmak için: http://localhost:{port}\n")
    app.run(host='0.0.0.0', port=port, debug=False)
