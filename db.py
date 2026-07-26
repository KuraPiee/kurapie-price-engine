import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_FILE = os.path.join(os.path.dirname(__file__), "kurapie_history.db")

class DatabaseManager:
    @staticmethod
    def get_connection():
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def init_db():
        """Veritabanı tablolarını ilklendirir."""
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            # Aramalar tablosu
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS searches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    result_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Ürün fiyat geçmişi tablosu
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    search_id INTEGER,
                    product_title TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    url TEXT NOT NULL,
                    price REAL NOT NULL,
                    shipping_fee REAL DEFAULT 0.0,
                    total_price REAL NOT NULL,
                    cart_discount REAL DEFAULT 0.0,
                    relevance_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (search_id) REFERENCES searches(id)
                )
            """)
            conn.commit()

    @staticmethod
    def save_search_results(query: str, products: List[Any]) -> int:
        """Aramayı ve ürün sonuçlarını veritabanına kaydeder."""
        try:
            DatabaseManager.init_db()
            with DatabaseManager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO searches (query, result_count) VALUES (?, ?)",
                    (query, len(products))
                )
                search_id = cursor.lastrowid

                for p in products:
                    cart_disc = getattr(p, 'cart_discount', 0.0)
                    cursor.execute("""
                        INSERT INTO price_history 
                        (search_id, product_title, platform, url, price, shipping_fee, total_price, cart_discount, relevance_score)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        search_id, p.title, p.platform, p.url, p.price,
                        p.shipping_fee, p.total_price, cart_disc, p.relevance_score
                    ))
                conn.commit()
                return search_id
        except Exception as e:
            print(f"DB Save Error: {e}")
            return 0

    @staticmethod
    def get_recent_searches(limit: int = 10) -> List[Dict[str, Any]]:
        """Son yapılan aramaları getirir."""
        DatabaseManager.init_db()
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT query, result_count, created_at, COUNT(*) as query_count
                FROM searches
                GROUP BY query
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def get_product_price_history(url_or_title: str) -> List[Dict[str, Any]]:
        """Belirli bir ürünün geçmiş fiyat değişimlerini getirir."""
        DatabaseManager.init_db()
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT total_price, price, shipping_fee, created_at, platform
                FROM price_history
                WHERE url = ? OR product_title LIKE ?
                ORDER BY created_at ASC
            """, (url_or_title, f"%{url_or_title}%"))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def is_all_time_lowest_price(title: str, current_total_price: float) -> bool:
        """Ürünün şu anki fiyatının kayıtlardaki en düşük fiyat olup olmadığını kontrol eder."""
        DatabaseManager.init_db()
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT MIN(total_price) as min_price
                FROM price_history
                WHERE product_title LIKE ?
            """, (f"%{title[:20]}%",))
            row = cursor.fetchone()
            if row and row['min_price'] is not None:
                return current_total_price <= row['min_price']
        return True
