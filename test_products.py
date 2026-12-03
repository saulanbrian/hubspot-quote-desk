import json
from pathlib import Path

import pytest
from rest_framework.test import APIClient

from catalog.models import Product

pytestmark = pytest.mark.django_db

client = APIClient()

NEW_PRODUCT = {
    "sku": "CH-199",
    "name": "ErgoMesh Chair Deluxe",
    "family": "ErgoMesh Chair",
    "category": "Chairs",
    "color": "Black",
    "material": "mesh",
    "size": None,
    "unit": "pc",
    "price": 3900,
    "aliases": ["office chair", "task chair"],
}


def create_product(**overrides):
    return client.post("/products", data={**NEW_PRODUCT, **overrides}, format="json")


def test_create_product():
    response = create_product()
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["sku"] == "CH-199"
    assert body["name"] == "ErgoMesh Chair Deluxe"
    assert body["price"] == 3900
    assert body["aliases"] == ["office chair", "task chair"]
    assert body["search_text"] == (
        "ergomesh chair deluxe chairs black mesh office chair task chair"
    )
    assert body["created_at"]
    assert Product.objects.filter(sku="CH-199").exists()


def test_seeded_catalog_matches_catalog_json():
    """The seed migration must reproduce data/catalog.json exactly — the
    fuzzy-match scores in test_quote.py depend on it."""
    catalog = json.loads(Path("data/catalog.json").read_text())
    assert Product.objects.count() == len(catalog)
    for entry in catalog:
        product = Product.objects.get(sku=entry["sku"])
        assert product.search_text == entry["search_text"], entry["sku"]
        assert {a.alias for a in product.aliases.all()} == set(entry["aliases"]), entry["sku"]


def test_duplicate_sku_rejected():
    assert create_product().status_code == 201
    response = create_product()
    assert response.status_code == 400
    assert "sku" in response.json()


def test_missing_required_fields_rejected():
    response = client.post("/products", data={"sku": "XX-1"}, format="json")
    assert response.status_code == 400
    body = response.json()
    for field in ("name", "family", "category", "color", "material", "unit", "price"):
        assert field in body, field


def test_negative_price_rejected():
    response = create_product(price=-1)
    assert response.status_code == 400
    assert "price" in response.json()


def test_aliases_are_trimmed_and_deduped():
    response = create_product(
        aliases=["  Office Chair ", "office chair", "TASK  chair", ""]
    )
    assert response.status_code == 201
    assert response.json()["aliases"] == ["Office Chair", "TASK chair"]


def test_update_product():
    assert create_product().status_code == 201
    product_id = Product.objects.get(sku="CH-199").id

    response = client.patch(
        f"/products/{product_id}",
        data={"price": 4100, "aliases": ["deluxe chair"]},
        format="json",
    )
    assert response.status_code == 200
    body = response.json()
    assert body["price"] == 4100
    assert body["aliases"] == ["deluxe chair"]

    product = Product.objects.get(pk=product_id)
    assert product.price == 4100
    assert [a.alias for a in product.aliases.all()] == ["deluxe chair"]
    assert "deluxe chair" in product.search_text


def test_delete_product():
    assert create_product().status_code == 201
    product_id = Product.objects.get(sku="CH-199").id
    assert client.delete(f"/products/{product_id}").status_code == 204
    assert not Product.objects.filter(sku="CH-199").exists()


def test_list_products():
    response = client.get("/products")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == Product.objects.count() == 100
    assert body[0]["sku"]
    assert "search_text" in body[0]
    assert isinstance(body[0]["aliases"], list)


def test_created_product_is_quotable():
    """End-to-end proof that the quote engine reads the catalog from the DB."""
    assert create_product().status_code == 201
    response = client.post(
        "/quote-drafts",
        data={
            "request_id": "t",
            "lines": [{"request": "ErgoMesh Chair Deluxe", "qty": 2}],
        },
        format="json",
    )
    assert response.status_code == 200
    line = response.json()["lines"][0]
    assert line["match_sku"] == "CH-199"
    assert line["match_name"] == "ErgoMesh Chair Deluxe"
    assert line["unit_price"] == 3900
    assert line["line_total"] == 7800
    assert line["flags"] == []
