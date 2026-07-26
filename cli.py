import sys
import os
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.align import Align
from fetchers.search_aggregator import SearchAggregator
from db import DatabaseManager
from settings import SettingsManager

console = Console()

BANNER_ART = """[bold cyan]
██╗  ██╗██╗██╗██████╗  █████╗ ██████╗ ██╗███████╗
██║ ██╔╝██║██║██╔══██╗██╔══██╗██╔══██╗██║██╔════╝
█████═╝ ██║██║██████╔╝███████║██████╔╝██║█████╗  
██╔═██╗ ██║██║██╔══██╗██╔══██║██╔═══╝ ██║██╔══╝  
██║  ██╗██║██║██║  ██║██║  ██║██║     ██║███████╗
╚═╝  ╚═╝╚═╝╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝
[/bold cyan]
[bold yellow]💰 F U K A R A L I K   Ç Ö Z Ü C Ü   v2.0 💰[/bold yellow]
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

def show_settings_menu():
    """İnteraktif Ayarlar Menüsü (s / shift+s)."""
    while True:
        cfg = SettingsManager.load_config()
        render_banner()
        console.print(Panel("[bold cyan]⚙️ AYARLAR VE YAPILANDIRMA MENÜSÜ[/bold cyan]", style="bold blue"))
        
        console.print(f"1. Varsayılan Arama Terimi: [yellow]{cfg.get('default_query')}[/yellow]")
        console.print(f"2. Maksimum Gösterilecek Ürün Sayısı: [yellow]{cfg.get('max_results')}[/yellow]")
        console.print(f"3. Varsayılan Kargo Ücreti: [yellow]{cfg.get('default_shipping_fee')} TL[/yellow]")
        console.print(f"4. Kargo Bedava Sınırı: [yellow]{cfg.get('free_shipping_threshold')} TL[/yellow]")
        console.print("5. Ana Menüye / Aramaya Dön (Çıkış)")
        
        choice = Prompt.ask("\n[bold yellow]Değiştirmek istediğiniz ayar numarası (1-5)[/bold yellow]").strip()
        
        if choice == "1":
            new_val = Prompt.ask("Yeni varsayılan arama terimi").strip()
            if new_val:
                SettingsManager.update_key("default_query", new_val)
        elif choice == "2":
            new_val = Prompt.ask("Maksimum ürün sayısı (5-50)").strip()
            if new_val.isdigit():
                SettingsManager.update_key("max_results", int(new_val))
        elif choice == "3":
            new_val = Prompt.ask("Kargo ücreti (TL)").strip()
            try:
                SettingsManager.update_key("default_shipping_fee", float(new_val))
            except ValueError:
                pass
        elif choice == "4":
            new_val = Prompt.ask("Kargo bedava limiti (TL)").strip()
            try:
                SettingsManager.update_key("free_shipping_threshold", float(new_val))
            except ValueError:
                pass
        elif choice in ["5", "q", "exit", "b"]:
            break

def show_history_menu():
    """Son Aramalar ve Fiyat Geçmişi Görünümü (h / history)."""
    render_banner()
    console.print(Panel("[bold cyan]📜 ARAMA VE FİYAT GEÇMİŞİ (SQLite Kayıtları)[/bold cyan]", style="bold magenta"))
    
    recent = DatabaseManager.get_recent_searches(15)
    if not recent:
        console.print("[yellow]Henüz veritabanında kaydedilmiş arama geçmişi yok.[/yellow]")
        Prompt.ask("\n[dim]Devam etmek için Enter'a bas...[/dim]")
        return
        
    table = Table(show_lines=True)
    table.add_column("#", justify="center", style="dim", width=4)
    table.add_column("Arama Terimi", justify="left", style="bold cyan")
    table.add_column("Bulunan Ürün", justify="center", style="yellow")
    table.add_column("Arama Tarihi", justify="center", style="green")
    
    for idx, row in enumerate(recent, 1):
        table.add_row(
            str(idx),
            row['query'],
            f"{row['result_count']} adet",
            str(row['created_at'])[:19]
        )
    console.print(table)
    Prompt.ask("\n[dim]Devam etmek için Enter'a bas...[/dim]")

def run_cli():
    render_banner()
    cfg = SettingsManager.load_config()
    
    while True:
        try:
            console.print("[bold yellow]👉 Ne aramak istiyorsun?[/bold yellow] [dim](Kısayollar: 's': Ayarlar, 'h': Geçmiş, 'q': Çıkış)[/dim]")
            query = Prompt.ask("[bold cyan]Kurapie>[/bold cyan]").strip()
            
            if not query:
                query = cfg.get("default_query", "60 40 lehim teli 0.75 mm")
                
            if query.lower() in ['q', 'exit', 'cikis', 'çıkış', 'quit']:
                console.print("\n[bold red]👋 Kurapie Fukaralık Çözücü kapatılıyor. Parayı cebinde tutmayı unutma![/bold red]\n")
                break
                
            if query.lower() in ['s', 'S', 'settings', 'ayarlar', 'shift+s']:
                show_settings_menu()
                render_banner()
                continue

            if query.lower() in ['h', 'history', 'gecmis', 'geçmiş']:
                show_history_menu()
                render_banner()
                continue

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
                
            max_res = cfg.get("max_results", 20)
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
            
            for i, p in enumerate(results[:max_res], 1):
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
                    
                # En düşük fiyat / sepette indirim etiketi
                extra_tag = ""
                if getattr(p, 'cart_discount', 0) > 0:
                    extra_tag = f" [bold red]🛒 Sepette İndirim![/bold red]"
                elif getattr(p, 'is_lowest_price', False):
                    extra_tag = f" [bold gold1]🔥 En Düşük Fiyat![/bold gold1]"

                title_clean = p.title.replace("[", "(").replace("]", ")")
                if len(title_clean) > 55:
                    title_display = title_clean[:52] + "..."
                else:
                    title_display = title_clean
                    
                clickable_link = f"[link={p.url}][bold white]{title_display}[/bold white]{extra_tag}\n[dim blue]🔗 {p.url[:60]}...[/dim blue][/link]"
                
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
            console.print("\n[bold dim cyan]💡 İpucu: Linklere Ctrl+Tıklama yapabilirsin. 's': Ayarlar | 'h': Geçmiş[/bold dim cyan]\n")
            
        except KeyboardInterrupt:
            console.print("\n\n[bold red]İşlem iptal edildi. Görüşmek üzere![/bold red]\n")
            break
        except Exception as e:
            console.print(f"\n[bold red]Hata oluştu: {e}[/bold red]\n")

if __name__ == "__main__":
    run_cli()
