"""Tests for the Product model."""

import pytest
from pydantic import ValidationError

from models import Product


def test_valid_product() -> None:
    """A product with good data is created."""
    product = Product(name="Pen", price=2.5, in_stock=True)
    assert product.name == "Pen"
    assert product.price == 2.5


def test_bad_price_raises() -> None:
    """A price of 0 or less is rejected."""
    with pytest.raises(ValidationError):
        Product(name="Pen", price=0, in_stock=True)


def test_missing_field_raises() -> None:
    """A product without in_stock is rejected."""
    with pytest.raises(ValidationError):
        Product(name="Pen", price=2.5)


def test_price_text_is_converted() -> None:
    """A price sent as text is converted to a number."""
    product = Product(name="Pen", price="10", in_stock=True)
    assert product.price == 10.0
