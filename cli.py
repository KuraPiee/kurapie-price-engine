import sys
import os
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich.align import Align
from fetchers.search_aggregator import SearchAggregator

console = Console()

BANNER_ART = """[bold cyan]
██╗  ██╗██╗██╗██████╗  █████╗ ██████╗ ██╗███████╗
██║ ██╔╝██║██║██╔══██╗██╔══██╗██╔══██╗██║██╔════╝
█████═╝ ██║██║██████╔╝███████║██████╔╝██║█████╗  
██╔═██╗ ██║██║██╔══██╗██╔══██║██╔═══╝ ██║██╔══╝  
██║  ██╗██║██║██║  ██║██║  ██║██║     ██║███████╗
╚═╝  ╚═╝╚═╝╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝
[/bold cyan]
[bold yellow]💰 F U K A R A L I K   Ç Ö Z Ü C Ü   v1.0 💰[/bold yellow]
[dim]Hepsiburada • Trendyol • Amazon TR • N11 • PTTAVM Kargo Dahil En Ucuz Bulucu[/dim]
"""

PLATFORM_STYLES = {
    "N11": "bold white on red",
    "Trendyol": "bold white on #f97316",
    "Hepsiburada": "bold black on #eab308",
    "Amazon TR": "bold black on #f59e0b",
    "PTTAVM": "bold white on #0284c7"
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_platform_badge(platform: str) -> str:
    style = PLATFORM_STYLES.get(platform, "bold white on blue")
    return f"[{style}] {platform} [/{style}]"

def render_banner():
    clear_screen()
    console.print(Align.center(BANNER_ART))
    console.print(Align.center("[dim white]─────────────────────────────────────────────────────────────────────────────[/dim white]\n"))

def run_cli():
    render_banner()
    
    while True:
        try:
            console.print("[bold yellow]👉 Ne aramak istiyorsun?[/bold yellow] [dim](Örn: '60 40 lehim teli 0.75 mm', Çıkış: 'q', Temizle: 'c')[/dim]")
            query = Prompt.ask("[bold cyan]Kurapie>[/bold cyan]").strip()
            
            if not query:
                continue
                
            if query.lower() in ['q', 'exit', 'cikis', 'çıkış', 'quit']:
                console.print("\n[bold red]👋 Kurapie Fukaralık Çözücü kapatılıyor. Parayı cebinde tutmayı unutma![/bold red]\n")
                break
                
            if query.lower() in ['c', 'clear', 'cls', 'temizle']:
                render_banner()
                continue

            if query.lower() in ['web', 'gui']:
                console.print("\n[bold green]🌐 Web Paneli Başlatılıyor... Tarayıcıda http://localhost:5000 adresini açabilirsiniz.[/bold green]")
                from web_app import app
                app.run(host="0.0.0.0", port=5000, debug=False)
                break

            console.print()
            with console.status(f"[bold green]🔎 '{query}' için tüm pazaryerleri eşzamanlı taranıyor ve kargo dahil fiyatlar hesaplanıyor...[/bold green]", spinner="dots12"):
                start_time = time.time()
                results = SearchAggregator.search_all(query)
                elapsed = time.time() - start_time
                
            if not results:
                console.print(f"\n[bold red]❌ '{query}' için hiçbir ürün bulunamadı. Lütfen kelimeleri kontrol edip tekrar dene.[/bold red]\n")
                continue
                
            console.print(f"\n✨ [bold cyan]{len(results)}[/bold cyan] ürün [bold yellow]{elapsed:.2f}[/bold yellow] saniyede bulundu & kargo dahil net fiyata göre sıralandı:\n")
            
            table = Table(
                title=f"💸 '{query}' En Ucuz Kargo Dahil Sonuçlar 💸",
                show_header=True,
                header_style="bold magenta",
                show_lines=True,
                expand=True
            )
            
            table.add_column("#", justify="center", style="bold dim", width=5)
            table.add_column("Pazaryeri", justify="center", width=14)
            table.add_column("Uyum", justify="center", width=7)
            table.add_column("Net Toplam (Kargo Dahil)", justify="right", style="bold green", width=22)
            table.add_column("Ürün Fiyatı", justify="right", style="cyan", width=12)
            table.add_column("Kargo Ücreti", justify="center", width=14)
            table.add_column("Ürün Adı ve Mağaza Linki", justify="left")
            
            for i, p in enumerate(results[:25], 1):
                badge = get_platform_badge(p.platform)
                
                # Uyum skor renkleri
                if p.relevance_score >= 85:
                    score_str = f"[bold green]%{p.relevance_score:.0f}[/bold green]"
                elif p.relevance_score >= 60:
                    score_str = f"[bold yellow]%{p.relevance_score:.0f}[/bold yellow]"
                else:
                    score_str = f"[bold red]%{p.relevance_score:.0f}[/bold red]"
                    
                # Kargo biçimlendirmesi
                if p.free_shipping:
                    ship_str = "[bold green]ÜCRETSİZ[/bold green]"
                else:
                    ship_str = f"[bold yellow]+{p.shipping_fee:.2f} TL[/bold yellow]"
                    
                # Tıklanabilir Hyperlink
                title_clean = p.title.replace("[", "(").replace("]", ")")
                if len(title_clean) > 65:
                    title_display = title_clean[:62] + "..."
                else:
                    title_display = title_clean
                    
                clickable_link = f"[link={p.url}][bold white]{title_display}[/bold white]\n[dim blue]🔗 {p.url[:65]}...[/dim blue][/link]"
                
                # En ucuz ilk 3 ürüne özel taç / yıldız emojisi
                rank_str = str(i)
                if i == 1:
                    rank_str = "🥇 1"
                elif i == 2:
                    rank_str = "🥈 2"
                elif i == 3:
                    rank_str = "🥉 3"

                table.add_row(
                    rank_str,
                    badge,
                    score_str,
                    f"[bold green]{p.total_price:.2f} TL[/bold green]",
                    f"{p.price:.2f} TL",
                    ship_str,
                    clickable_link
                )
                
            console.print(table)
            console.print("\n[bold dim cyan]💡 İpucu: Mavi linklere Ctrl+Tıklama yaparak doğrudan mağaza sayfasına gidebilirsin.[/bold dim cyan]\n")
            
        except KeyboardInterrupt:
            console.print("\n\n[bold red]İşlem iptal edildi. Görüşmek üzere![/bold red]\n")
            break
        except Exception as e:
            console.print(f"\n[bold red]Hata oluştu: {e}[/bold red]\n")

if __name__ == "__main__":
    run_cli()
