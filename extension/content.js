(function() {
  console.log("Kurapie Fukaralık Çözücü Eklentisi Aktif!");

  // Ürün başlığı tespiti
  function getProductTitle() {
    let title = document.querySelector('h1')?.innerText?.trim() || 
                document.querySelector('meta[property="og:title"]')?.content || 
                document.title;
    return title ? title.replace(/\s+/g, ' ').slice(0, 70) : "";
  }

  // Ürün fiyatı tespiti (sayfadaki mevcut fiyat)
  function getPagePrice() {
    const metaPrice = document.querySelector('meta[property="product:price:amount"]')?.content ||
                      document.querySelector('meta[property="og:price:amount"]')?.content;
    if (metaPrice) return parseFloat(metaPrice);

    const priceText = document.body.innerText.match(/(\d+[\.,]\d+)\s*TL/i);
    if (priceText) return parseFloat(priceText[1].replace('.', '').replace(',', '.'));
    return 0;
  }

  const title = getProductTitle();
  const currentPrice = getPagePrice();

  if (!title || title.length < 5) return;

  // Localhost Kurapie API'sine sor
  fetch('http://localhost:5000/api/search?q=' + encodeURIComponent(title))
    .then(res => res.json())
    .then(data => {
      if (!data.results || data.results.length === 0) return;

      const bestDeal = data.results[0]; // En ucuz kargo dahil ürün
      
      // Eğer başka bir platformda daha ucuzsa bildirim aç
      if (bestDeal && bestDeal.total_price < currentPrice && !window.location.href.includes(bestDeal.url)) {
        const diff = (currentPrice - bestDeal.total_price).toFixed(2);
        showWidget(bestDeal, diff);
      }
    })
    .catch(err => console.log("Kurapie Local API bağlı değil:", err));

  function showWidget(deal, diff) {
    const host = document.createElement('div');
    host.id = 'kurapie-widget-host';
    host.innerHTML = `
      <div class="kurapie-card">
        <div class="kurapie-header">
          <span>💰 KURAPIE FUKARALIK ÇÖZÜCÜ</span>
          <span class="kurapie-close" id="kurapieClose">✕</span>
        </div>
        <div class="kurapie-body">
          Bu ürün <strong>${deal.platform}</strong> mağazasında kargo dahil <span class="kurapie-price">${deal.total_price.toFixed(2)} TL</span>! <br>
          <span style="color: #22c55e; font-weight:600;">Tam ${diff} TL daha ucuz! 🔥</span>
        </div>
        <a href="${deal.url}" target="_blank" class="kurapie-btn">Fırsata Git & Satın Al ➔</a>
      </div>
    `;
    document.body.appendChild(host);

    document.getElementById('kurapieClose').onclick = () => host.remove();
  }
})();
