from decimal import Decimal

import pytest
from pydantic import ValidationError

from main import extract_product


def test_extract_product_from_text():
    text = """
    Here is the product information:

    {
        "name": "Laptop",
        "price": "1499.99",
        "in_stock": true
    }

    Please process this product.
    """

    product = extract_product(text)

    assert product.name == "Laptop"
    assert product.price == Decimal("1499.99")
    assert product.in_stock is True


def test_extract_product_invalid_json():
    text = """
    Product information:
    { invalid json }
    """

    with pytest.raises(ValueError, match="No valid JSON object found"):
        extract_product(text)


def test_extract_product_invalid_data():
    text = """
    {
        "name": "Laptop",
        "price": "1499.99",
        "in_stock": "maybe"
    }
    """

    with pytest.raises(ValidationError):
        extract_product(text)
