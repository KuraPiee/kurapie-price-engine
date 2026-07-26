import sys
import argparse

def main():
    parser = argparse.ArgumentParser(description="Akıllı Fiyat Karşılaştırıcı (Kargo Dahil En Ucuz Bulucu)")
    parser.add_argument("--web", action="store_true", help="Web arayüzünü başlatır (localhost:5000)")
    parser.add_argument("--cli", action="store_true", help="Terminal arayüzünü başlatır")
    args = parser.parse_args()

    if args.web:
        from web_app import app
        print("🚀 Web Paneli Başlatılıyor... http://localhost:5000")
        app.run(host="0.0.0.0", port=5000, debug=False)
    elif args.cli:
        from cli import run_cli
        run_cli()
    else:
        print("=== AKILLI FİYAT KARŞILAŞTIRICI ===")
        print("1. Web Paneli (Tarayıcıda Çalışan Görsel Arayüz)")
        print("2. Terminal (CLI) Arayüzü")
        choice = input("Seçiminiz (1 veya 2, varsayılan 1): ").strip()
        
        if choice == "2":
            from cli import run_cli
            run_cli()
        else:
            from web_app import app
            print("\n🚀 Web Paneli Başlatılıyor... http://localhost:5000")
            app.run(host="0.0.0.0", port=5000, debug=False)

if __name__ == "__main__":
    main()
