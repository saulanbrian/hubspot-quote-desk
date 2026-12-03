"""Quote engine: fuzzy matching, pricing, shipping, and summary building.

Ported from the original FastAPI main.py unchanged, except load_data() which
now reads the product catalog from SQLite instead of data/catalog.json.
Price rules still come from data/price_rules.json.
"""

import json
from pathlib import Path

from rapidfuzz import fuzz, process, utils

from catalog.models import Product

RUN_ID = "q-0001"
NEAR_TIE_DELTA = 3
WEAK_MATCH_MIN = 70

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_rules():
    return json.loads((DATA_DIR / "price_rules.json").read_text())


def load_catalog():
    return [
        {
            "sku": p.sku,
            "name": p.name,
            "family": p.family,
            "category": p.category,
            "color": p.color,
            "material": p.material,
            "size": p.size,
            "unit": p.unit,
            "price": p.price,
            "search_text": p.search_text,
        }
        for p in Product.objects.prefetch_related("aliases")
    ]


def find_matches(request, catalog, texts):
    results = process.extract(
        request,
        texts,
        scorer=fuzz.token_set_ratio,
        processor=utils.default_process,
        limit=len(catalog),
    )
    top = results[0][1]
    ties = [r for r in results if r[1] >= top - NEAR_TIE_DELTA]
    return results, ties


def candidates_from(results, catalog):
    return [
        {"sku": catalog[i]["sku"], "name": catalog[i]["name"], "score": round(s)}
        for _, s, i in results
    ]


def volume_discount(qty, rules):
    percent = 0
    for rule in rules["volume_discounts"]:
        if qty >= rule["min_qty"]:
            percent = rule["percent"]
    return percent


def shipping_for(city, subtotal, rules):
    shipping = rules["shipping"]
    if not city or not city.strip():
        return None, 0, "missing delivery city"
    key = city.strip().lower().split(",")[0].strip()
    zones = shipping["city_to_zone"]
    zone = zones.get(key) or zones.get(key.removesuffix(" city"))
    if zone is None:
        return None, 0, f"{city.strip()}: unknown shipping zone"
    fee = shipping["zone_fees"][zone]
    if subtotal >= shipping["free_shipping_over"]:
        fee = 0
    return zone, fee, None


def build_summary(lines, shipping, review_reasons):
    items = []
    for line in lines:
        if line["match_sku"] is None:
            items.append(f"  - {line['request']} — needs review")
            continue
        price = f"{line['unit_price']:,}"
        if line.get("discount_percent"):
            price += f" ({line['discount_percent']}% off)"
        items.append(
            f"  - {line['qty']} x {line['match_name']} @ {price} = {line['line_total']:,}"
        )

    subtotal = sum(l["line_total"] for l in lines if l["line_total"] is not None)
    zone, fee = shipping["zone"], shipping["fee"]
    if fee > 0:
        shipping_line = f"Shipping ({zone}): {fee:,}"
    elif zone:
        shipping_line = f"Shipping ({zone}): Free"
    else:
        shipping_line = "Shipping: unavailable"

    items_block = "\n".join(["Items:"] + items) if items else "Items: none"
    top = "\n\n".join(
        [
            items_block,
            "\n".join(
                [
                    shipping_line,
                    f"Subtotal: {subtotal:,}",
                    f"Total: {subtotal + fee:,}",
                ]
            ),
        ]
    )
    if review_reasons:
        return top + "\n\n" + "\n".join(
            ["Needs review:"] + [f"  - {r}" for r in review_reasons]
        )
    return top


def draft_quote(*, request_id, delivery_city, lines):
    """Build a quote draft.

    lines: list of dicts with keys request (str), qty (int | None), unit (str | None)
    """
    rules = load_rules()
    catalog = load_catalog()

    if not lines:
        zone, _, _ = shipping_for(delivery_city, 0, rules)
        shipping = {"zone": zone, "fee": 0}
        return {
            "run_id": RUN_ID,
            "status": "done",
            "lines": [],
            "shipping": shipping,
            "subtotal": 0,
            "total": 0,
            "summary": build_summary([], shipping, ["no products identified"]),
        }

    texts = [p["search_text"] for p in catalog]

    result_lines = []
    review_reasons = []
    subtotal = 0

    for line in lines:
        flags = []
        request_text = line["request"]
        qty = line.get("qty")
        if qty is None:
            qty = 1
            flags.append("missing quantity assumed 1")

        results, ties = find_matches(request_text, catalog, texts)
        score = round(results[0][1])

        if score < WEAK_MATCH_MIN:
            flags.append(f"weak match (best score {score})")
            result_lines.append(
                {
                    "request": request_text,
                    "qty": qty,
                    "match_sku": None,
                    "match_name": None,
                    "match_score": score,
                    "unit_price": None,
                    "line_total": None,
                    "flags": flags,
                    "candidates": candidates_from(results[:5], catalog),
                }
            )
        elif len(ties) == 1:
            product = catalog[ties[0][2]]
            percent = volume_discount(qty, rules)
            unit_price = product["price"]
            line_total = round(unit_price * qty * (1 - percent / 100))
            subtotal += line_total
            result_lines.append(
                {
                    "request": request_text,
                    "qty": qty,
                    "match_sku": product["sku"],
                    "match_name": product["name"],
                    "match_score": score,
                    "unit_price": unit_price,
                    "discount_percent": percent,
                    "line_total": line_total,
                    "flags": flags,
                }
            )
        else:
            flags.append(f"ambiguous: {len(ties)} close matches")
            result_lines.append(
                {
                    "request": request_text,
                    "qty": qty,
                    "match_sku": None,
                    "match_name": None,
                    "match_score": score,
                    "unit_price": None,
                    "line_total": None,
                    "flags": flags,
                    "candidates": candidates_from(ties, catalog),
                }
            )

        for flag in flags:
            if flag.startswith("ambiguous"):
                review_reasons.append(f"{request_text}: ambiguous match")
            elif flag.startswith("weak"):
                review_reasons.append(f"{request_text}: weak match")
            else:
                review_reasons.append(f"{request_text}: {flag}")

    zone, fee, shipping_reason = shipping_for(delivery_city, subtotal, rules)
    if shipping_reason:
        review_reasons.append(shipping_reason)

    if subtotal < rules["minimum_order_value"]:
        review_reasons.append("subtotal below minimum order value")

    shipping = {"zone": zone, "fee": fee}

    return {
        "run_id": RUN_ID,
        "status": "done",
        "lines": result_lines,
        "shipping": shipping,
        "subtotal": subtotal,
        "total": subtotal + fee,
        "summary": build_summary(result_lines, shipping, review_reasons),
    }
