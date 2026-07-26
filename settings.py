import os
import json
from typing import Dict, Any

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "default_query": "60 40 lehim teli 0.75 mm",
    "max_results": 20,
    "min_relevance_score": 30.0,
    "default_shipping_fee": 39.90,
    "free_shipping_threshold": 300.0,
    "enabled_platforms": {
        "N11": True,
        "Trendyol": True,
        "Hepsiburada": True,
        "Amazon TR": True,
        "PTTAVM": True
    },
    "sort_by": "total_price", # total_price, price, relevance
    "auto_open_links": False,
    "currency_symbol": "TL"
}

class SettingsManager:
    @staticmethod
    def load_config() -> Dict[str, Any]:
        """Ayarları config.json dosyasından yükler."""
        if not os.path.exists(CONFIG_FILE):
            SettingsManager.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()
        
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # eksik anahtarları tamamla
                for k, v in DEFAULT_CONFIG.items():
                    if k not in config:
                        config[k] = v
                return config
        except Exception:
            return DEFAULT_CONFIG.copy()

    @staticmethod
    def save_config(config: Dict[str, Any]) -> bool:
        """Ayarları config.json dosyasına kaydeder."""
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"Config save error: {e}")
            return False

    @staticmethod
    def update_key(key: str, value: Any) -> bool:
        """Belirli bir ayar anahtarını günceller."""
        cfg = SettingsManager.load_config()
        cfg[key] = value
        return SettingsManager.save_config(cfg)
