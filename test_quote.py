import json

import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

client = APIClient()
FLAG_ANYWAY = {"T02", "T03", "T14"}


def post_quote(lines, delivery_city=None):
    body = {
        "request_id": "test",
        "lines": [{"request": text, "qty": qty} for text, qty in lines],
    }
    if delivery_city:
        body["delivery_city"] = delivery_city
    response = client.post("/quote-drafts", data=body, format="json")
    assert response.status_code == 200
    return response.json()


def test_catalog_lines():
    cases = json.load(open("data/test_lines.json"))
    for case in cases:
        data = post_quote([(case["text"], 1)])
        line = data["lines"][0]
        flagged = bool(line["flags"])

        if case["should_flag"] or case["id"] in FLAG_ANYWAY:
            assert flagged, case["id"]
            assert line["match_sku"] is None, case["id"]
            candidates = {c["sku"] for c in line["candidates"]}
            assert set(case["expected_skus"]) <= candidates, case["id"]
            assert "Needs review:" in data["summary"], case["id"]
        else:
            assert not flagged, case["id"]
            assert line["match_sku"] == case["expected_skus"][0], case["id"]
            assert line["unit_price"] is not None, case["id"]
            assert line["line_total"] == line["unit_price"], case["id"]


def test_ideal_example():
    data = post_quote(
        [("black mesh office chairs", 20), ("standing desks", 5)],
        delivery_city="Cebu",
    )
    chairs, desks = data["lines"]

    assert data["run_id"] == "q-0001"
    assert data["status"] == "done"
    assert chairs == {
        "request": "black mesh office chairs",
        "qty": 20,
        "match_sku": "CH-101",
        "match_name": "ErgoMesh Chair Black",
        "match_score": 100,
        "unit_price": 3200,
        "discount_percent": 10,
        "line_total": 57600,
        "flags": [],
    }
    assert desks["qty"] == 5
    assert desks["match_sku"] is None
    assert desks["match_score"] == 100
    assert desks["unit_price"] is None
    assert desks["line_total"] is None
    assert desks["flags"] == ["ambiguous: 10 close matches"]
    assert {c["sku"] for c in desks["candidates"]} == {
        "DK-101",
        "DK-102",
        "DK-103",
        "DK-104",
        "DK-105",
        "DK-106",
        "DK-107",
        "DK-108",
        "DK-109",
        "DK-110",
    }
    assert data["shipping"] == {"zone": "Visayas", "fee": 2800}
    assert data["subtotal"] == 57600
    assert data["total"] == 60400
    assert data["summary"] == (
        "Items:\n"
        "  - 20 x ErgoMesh Chair Black @ 3,200 (10% off) = 57,600\n"
        "  - standing desks — needs review\n"
        "\n"
        "Shipping (Visayas): 2,800\n"
        "Subtotal: 57,600\n"
        "Total: 60,400\n"
        "\n"
        "Needs review:\n"
        "  - standing desks: ambiguous match"
    )


def test_empty_lines():
    data = post_quote([])
    assert data["lines"] == []
    assert data["shipping"] == {"zone": None, "fee": 0}
    assert data["subtotal"] == 0
    assert data["total"] == 0
    assert data["summary"] == (
        "Items: none\n"
        "\n"
        "Shipping: unavailable\n"
        "Subtotal: 0\n"
        "Total: 0\n"
        "\n"
        "Needs review:\n"
        "  - no products identified"
    )


def test_empty_lines_with_city():
    data = post_quote([], delivery_city="Cebu")
    assert data["shipping"] == {"zone": "Visayas", "fee": 0}
    assert data["total"] == 0
    assert "Shipping (Visayas): Free" in data["summary"]
    assert "no products identified" in data["summary"]


def test_lines_field_omitted():
    response = client.post("/quote-drafts", data={"request_id": "x"}, format="json")
    assert response.status_code == 200
    data = response.json()
    assert data["lines"] == []
    assert data["total"] == 0
    assert "no products identified" in data["summary"]


def test_weak_match():
    data = post_quote([("air purifier", 3)])
    line = data["lines"][0]
    assert line["match_sku"] is None
    assert line["match_name"] is None
    assert line["unit_price"] is None
    assert line["line_total"] is None
    assert line["flags"] == ["weak match (best score 30)"]
    assert len(line["candidates"]) == 5
    assert all(c["score"] < 70 for c in line["candidates"])
    assert "Needs review:" in data["summary"]
    assert "air purifier: weak match" in data["summary"]


def test_missing_qty_assumed():
    data = post_quote([("black mesh office chairs", None)])
    line = data["lines"][0]
    assert line["qty"] == 1
    assert line["match_sku"] == "CH-101"
    assert line["flags"] == ["missing quantity assumed 1"]
    assert "black mesh office chairs: missing quantity assumed 1" in data["summary"]


def test_unknown_city():
    data = post_quote([("black mesh office chairs", 1)], delivery_city="Atlantis")
    assert data["shipping"] == {"zone": None, "fee": 0}
    assert "Atlantis: unknown shipping zone" in data["summary"]


def test_missing_city():
    data = post_quote([("black mesh office chairs", 1)])
    assert data["shipping"] == {"zone": None, "fee": 0}
    assert "missing delivery city" in data["summary"]


def test_below_minimum_order():
    data = post_quote([("footrest black", 1)])
    assert data["subtotal"] == 950
    assert "subtotal below minimum order value" in data["summary"]


def test_free_shipping():
    data = post_quote([("conference table 10 seater 300cm walnut", 50)], delivery_city="Cebu")
    line = data["lines"][0]
    assert line["match_sku"] == "TB-103"
    assert line["discount_percent"] == 15
    assert line["line_total"] == round(28800 * 50 * 0.85)
    assert data["shipping"] == {"zone": "Visayas", "fee": 0}
    assert data["total"] == data["subtotal"]
    assert "Needs review:" not in data["summary"]
    assert "Shipping (Visayas): Free" in data["summary"]
