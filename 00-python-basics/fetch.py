"""Fetch products from a public test API and print the 3 cheapest."""

import asyncio

import httpx

from models import Product

API_URL = "https://dummyjson.com/products"


async def fetch_products() -> list[Product]:
    """Get products from the API and turn them into Product objects."""
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(API_URL)
        response.raise_for_status()
    data = response.json()
    return [
        Product(name=item["title"], price=item["price"], in_stock=item["stock"] > 0)
        for item in data["products"]
    ]


def cheapest(products: list[Product], count: int = 3) -> list[Product]:
    """Return the cheapest products, lowest price first."""
    return sorted(products, key=lambda p: p.price)[:count]


async def main() -> None:
    """Fetch the products and print the cheapest ones."""
    products = await fetch_products()
    for product in cheapest(products):
        print(f"{product.name}: ${product.price}")


if __name__ == "__main__":
    asyncio.run(main())
