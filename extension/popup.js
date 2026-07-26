document.getElementById('searchBtn').addEventListener('click', () => {
  const q = document.getElementById('popupSearch').value.trim();
  if (!q) return;

  const status = document.getElementById('status');
  status.innerHTML = "Taranıyor...";

  fetch('http://localhost:5000/api/search?q=' + encodeURIComponent(q))
    .then(r => r.json())
    .then(data => {
      if (data.results && data.results.length > 0) {
        const top = data.results[0];
        status.innerHTML = `
          <div style="background: rgba(30, 41, 59, 0.9); padding: 8px; border-radius: 6px; margin-top: 8px;">
            <strong>${top.platform}:</strong> ${top.title.slice(0, 35)}...<br>
            <strong style="color: #22c55e;">${top.total_price.toFixed(2)} TL (Kargo Dahil)</strong><br>
            <a href="${top.url}" target="_blank" style="color: #38bdf8; font-size: 11px;">Mağazaya Git ➔</a>
          </div>
        `;
      } else {
        status.innerHTML = "Ürün bulunamadı.";
      }
    })
    .catch(() => {
      status.innerHTML = "<span style='color: #ef4444;'>Localhost 5000 servisine bağlanılamadı. Lütfen 'python main.py --web' komutunu çalıştırın.</span>";
    });
});
