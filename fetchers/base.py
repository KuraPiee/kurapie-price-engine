from dataclasses import dataclass
from typing import Optional

@dataclass
class ProductResult:
    title: str
    price: float
    shipping_fee: float
    total_price: float
    platform: str
    url: str
    image_url: Optional[str] = None
    seller: str = "Bilinmiyor"
    rating: float = 0.0
    relevance_score: float = 0.0
    free_shipping: bool = False
    cart_discount: float = 0.0
    is_lowest_price: bool = False

    def to_dict(self):
        return {
            "title": self.title,
            "price": self.price,
            "shipping_fee": self.shipping_fee,
            "total_price": self.total_price,
            "platform": self.platform,
            "url": self.url,
            "image_url": self.image_url,
            "seller": self.seller,
            "rating": self.rating,
            "relevance_score": self.relevance_score,
            "free_shipping": self.free_shipping,
            "cart_discount": self.cart_discount,
            "is_lowest_price": self.is_lowest_price
        }
