"""Generate the fake catalog, price rules, and matching test lines.

All data is fictional. Run from the repo root:
    python scripts/generate_catalog.py
"""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

PREFIX = {
    "Chairs": "CH",
    "Desks": "DK",
    "Tables": "TB",
    "Storage": "ST",
    "Seating": "SF",
    "Accessories": "AC",
}

# (family, category, material, aliases, [(size, color, price), ...])
FAMILIES = [
    # ---- Chairs ----
    (
        "ErgoMesh Chair",
        "Chairs",
        "mesh",
        ["ergonomic chair", "mesh chair", "office chair", "swivel chair"],
        [(None, "Black", 3200), (None, "Gray", 3200), (None, "White", 3300)],
    ),
    (
        "ErgoMesh Chair Armless",
        "Chairs",
        "mesh",
        ["armless chair", "mesh chair without arms"],
        [(None, "Black", 2800), (None, "Gray", 2800)],
    ),
    (
        "ErgoMesh Chair with Headrest",
        "Chairs",
        "mesh",
        ["mesh chair with headrest", "high back mesh chair", "headrest chair"],
        [(None, "Black", 4200), (None, "Gray", 4200)],
    ),
    (
        "Lumbar Pro Chair",
        "Chairs",
        "mesh",
        ["lumbar support chair", "premium ergonomic chair"],
        [(None, "Black", 5200), (None, "Gray", 5200)],
    ),
    (
        "Executive Leather Chair",
        "Chairs",
        "PU leather",
        ["boss chair", "executive chair", "leather chair", "director chair"],
        [(None, "Black", 6800), (None, "Brown", 6800)],
    ),
    (
        "Manager Chair Mid-Back",
        "Chairs",
        "PU leather",
        ["manager chair", "supervisor chair"],
        [(None, "Black", 4900), (None, "Brown", 4900)],
    ),
    (
        "Visitor Chair Stackable",
        "Chairs",
        "plastic and steel",
        ["guest chair", "waiting chair", "stackable chair", "monobloc chair"],
        [(None, "Black", 1450), (None, "Blue", 1450), (None, "Gray", 1450)],
    ),
    (
        "Visitor Chair Cushioned",
        "Chairs",
        "fabric",
        ["cushioned guest chair", "padded visitor chair"],
        [(None, "Black", 1900), (None, "Gray", 1900)],
    ),
    (
        "Task Chair Fabric",
        "Chairs",
        "fabric",
        ["clerical chair", "secretary chair", "staff chair", "basic office chair"],
        [(None, "Black", 2100), (None, "Blue", 2100), (None, "Gray", 2100)],
    ),
    (
        "Drafting Stool",
        "Chairs",
        "mesh and steel",
        ["tall stool", "high stool", "bar stool", "counter stool"],
        [(None, "Black", 3100)],
    ),
    (
        "Gaming Chair",
        "Chairs",
        "PU leather",
        ["gamer chair", "racing chair"],
        [(None, "Black and Red", 5600), (None, "Black and Blue", 5600)],
    ),
    (
        "Conference Chair Mesh",
        "Chairs",
        "mesh",
        ["meeting chair", "boardroom chair"],
        [(None, "Black", 3600), (None, "Gray", 3600)],
    ),
    (
        "Conference Chair Fabric",
        "Chairs",
        "fabric",
        ["upholstered meeting chair"],
        [(None, "Black", 3300), (None, "Navy", 3300)],
    ),
    (
        "Training Chair with Writing Pad",
        "Chairs",
        "plastic and steel",
        ["lecture chair", "school chair", "seminar chair"],
        [(None, "Black", 2600), (None, "Blue", 2600)],
    ),
    # ---- Desks ----
    (
        "Electric Standing Desk",
        "Desks",
        "laminated wood and steel",
        [
            "sit-stand desk",
            "sit stand desk",
            "adjustable desk",
            "height adjustable desk",
            "standing desk",
        ],
        [
            ("120cm", "Oak", 12500),
            ("120cm", "White", 12500),
            ("140cm", "Oak", 14500),
            ("140cm", "White", 14500),
            ("160cm", "Oak", 16500),
            ("160cm", "White", 16500),
        ],
    ),
    (
        "Manual Standing Desk",
        "Desks",
        "laminated wood and steel",
        ["crank standing desk", "manual adjustable desk"],
        [("120cm", "Oak", 8500), ("140cm", "Oak", 9500)],
    ),
    (
        "Standing Desk Converter",
        "Desks",
        "steel",
        ["desk riser", "sit-stand converter", "desktop riser"],
        [("80cm", "Black", 6800), ("80cm", "White", 6800)],
    ),
    (
        "Office Desk Straight",
        "Desks",
        "laminated wood",
        ["computer table", "office table", "workstation", "work desk"],
        [
            ("120cm", "White", 4200),
            ("120cm", "Walnut", 4200),
            ("140cm", "White", 4800),
            ("140cm", "Walnut", 4800),
            ("160cm", "White", 5400),
            ("160cm", "Walnut", 5400),
        ],
    ),
    (
        "L-Shaped Desk",
        "Desks",
        "laminated wood",
        ["corner desk", "L desk", "L shape desk", "l-shape table"],
        [
            ("140cm", "Walnut", 7800),
            ("140cm", "White", 7800),
            ("160cm", "Walnut", 8800),
            ("160cm", "White", 8800),
        ],
    ),
    (
        "Executive Desk",
        "Desks",
        "veneer wood",
        ["boss table", "manager desk", "director desk"],
        [("160cm", "Walnut", 18500), ("180cm", "Walnut", 21500)],
    ),
    (
        "Reception Desk Counter",
        "Desks",
        "laminated wood",
        ["front desk", "reception counter", "reception table"],
        [("180cm", "White", 24500), ("180cm", "Walnut", 24500)],
    ),
    (
        "Modular Workstation",
        "Desks",
        "laminated wood and fabric partitions",
        ["cubicle", "partition workstation", "call center desk"],
        [("2-seater", "Gray", 16800), ("4-seater", "Gray", 31500)],
    ),
    # ---- Tables ----
    (
        "Conference Table",
        "Tables",
        "laminated wood",
        ["meeting table", "boardroom table", "board table"],
        [
            ("6-seater 180cm", "Walnut", 15800),
            ("8-seater 240cm", "Walnut", 21800),
            ("10-seater 300cm", "Walnut", 28800),
        ],
    ),
    (
        "Folding Training Table",
        "Tables",
        "laminated wood and steel",
        ["foldable table", "seminar table", "training table"],
        [("120cm", "White", 3200), ("180cm", "White", 3900)],
    ),
    (
        "Round Meeting Table",
        "Tables",
        "laminated wood",
        ["discussion table", "small meeting table", "round table"],
        [
            ("90cm", "White", 6200),
            ("90cm", "Oak", 6200),
            ("120cm", "White", 8200),
            ("120cm", "Oak", 8200),
        ],
    ),
    (
        "Reception Coffee Table",
        "Tables",
        "wood and glass",
        ["center table", "lounge table"],
        [(None, "Black", 3400), (None, "Walnut", 3400)],
    ),
    # ---- Storage ----
    (
        "Steel Filing Cabinet",
        "Storage",
        "steel",
        ["file cabinet", "document cabinet", "drawer cabinet"],
        [
            ("2-drawer", "Gray", 5200),
            ("2-drawer", "Beige", 5200),
            ("3-drawer", "Gray", 6400),
            ("3-drawer", "Beige", 6400),
            ("4-drawer", "Gray", 7600),
            ("4-drawer", "Beige", 7600),
        ],
    ),
    (
        "Steel Cabinet Swing Door",
        "Storage",
        "steel",
        ["steel cabinet", "storage cabinet", "aparador", "office cabinet"],
        [(None, "Gray", 8400), (None, "Beige", 8400)],
    ),
    (
        "Locker 6-Door",
        "Storage",
        "steel",
        ["employee locker", "staff locker", "locker cabinet"],
        [(None, "Gray", 9800), (None, "Blue", 9800)],
    ),
    (
        "Bookshelf 5-Tier",
        "Storage",
        "laminated wood",
        ["book shelf", "display shelf", "shelf", "bookcase"],
        [(None, "Walnut", 4500), (None, "White", 4500)],
    ),
    (
        "Mobile Pedestal 3-Drawer",
        "Storage",
        "steel",
        ["drawer under desk", "rolling drawer", "mobile drawer", "pedestal"],
        [(None, "Black", 3600), (None, "White", 3600)],
    ),
    # ---- Seating ----
    (
        "Reception Sofa 2-Seater",
        "Seating",
        "fabric",
        ["waiting sofa", "couch", "loveseat"],
        [(None, "Black", 11500), (None, "Gray", 11500)],
    ),
    (
        "Reception Sofa 3-Seater",
        "Seating",
        "fabric",
        ["waiting area sofa", "couch", "lobby sofa"],
        [(None, "Black", 15800), (None, "Gray", 15800)],
    ),
    (
        "Waiting Bench 3-Seater",
        "Seating",
        "steel and PU",
        ["waiting area bench", "airport bench", "gang chair"],
        [(None, "Black", 7800)],
    ),
    # ---- Accessories ----
    (
        "Monitor Arm Single",
        "Accessories",
        "steel",
        ["monitor stand", "monitor mount", "single monitor arm"],
        [(None, "Black", 1800)],
    ),
    (
        "Monitor Arm Dual",
        "Accessories",
        "steel",
        ["dual monitor stand", "double monitor arm", "two monitor mount"],
        [(None, "Black", 3200)],
    ),
    (
        "Footrest",
        "Accessories",
        "plastic",
        ["foot rest", "under desk footrest"],
        [(None, "Black", 950)],
    ),
    (
        "Keyboard Tray Clamp-On",
        "Accessories",
        "steel",
        ["keyboard drawer", "keyboard shelf"],
        [(None, "Black", 1250)],
    ),
    (
        "Desk Lamp LED",
        "Accessories",
        "plastic",
        ["table lamp", "LED lamp", "study lamp"],
        [(None, "Black", 1100), (None, "White", 1100)],
    ),
    (
        "Under-Desk Cable Tray",
        "Accessories",
        "steel",
        ["cable management", "wire tray", "cable organizer"],
        [(None, "Black", 650)],
    ),
    (
        "Whiteboard",
        "Accessories",
        "aluminum frame",
        ["white board", "writing board"],
        [("120x90", "White", 3300), ("180x90", "White", 4900)],
    ),
    (
        "Mobile Whiteboard Stand",
        "Accessories",
        "steel frame",
        ["whiteboard with wheels", "rolling whiteboard"],
        [("120x90", "White", 5800)],
    ),
    (
        "Cork Board",
        "Accessories",
        "cork and wood frame",
        ["bulletin board", "pin board", "tack board"],
        [("90x120", "Natural", 1500)],
    ),
    (
        "Chair Mat PVC",
        "Accessories",
        "PVC",
        ["floor mat", "carpet protector", "chair floor protector"],
        [(None, "Clear", 1400)],
    ),
    (
        "Office Partition Panel",
        "Accessories",
        "fabric and aluminum",
        ["divider", "cubicle panel", "desk divider"],
        [(None, "Gray", 4100), (None, "Blue", 4100)],
    ),
]

catalog, counters = [], {}
for family, category, material, aliases, variants in FAMILIES:
    for size, color, price in variants:
        counters[category] = counters.get(category, 100) + 1
        sku = f"{PREFIX[category]}-{counters[category]}"
        parts = [family] + ([size] if size else []) + [color]
        name = " ".join(parts)
        text = " ".join([name, category, color, material, size or ""] + aliases)
        catalog.append(
            {
                "sku": sku,
                "name": name,
                "family": family,
                "category": category,
                "color": color,
                "material": material,
                "size": size,
                "unit": "pc",
                "price": price,
                "aliases": aliases,
                "search_text": " ".join(text.lower().split()),
            }
        )


def sku_of(family, color=None, size=None):
    hits = [
        p["sku"]
        for p in catalog
        if p["family"] == family
        and (color is None or p["color"] == color)
        and (size is None or p["size"] == size)
    ]
    return hits


price_rules = {
    "currency": "PHP",
    "volume_discounts": [
        {"min_qty": 10, "percent": 10},
        {"min_qty": 50, "percent": 15},
    ],
    "minimum_order_value": 5000,
    "shipping": {
        "zone_fees": {
            "Metro Manila": 1500,
            "Luzon": 2200,
            "Visayas": 2800,
            "Mindanao": 3500,
        },
        "free_shipping_over": 150000,
        "city_to_zone": {
            "manila": "Metro Manila",
            "quezon city": "Metro Manila",
            "makati": "Metro Manila",
            "taguig": "Metro Manila",
            "pasig": "Metro Manila",
            "mandaluyong": "Metro Manila",
            "pasay": "Metro Manila",
            "caloocan": "Metro Manila",
            "paranaque": "Metro Manila",
            "muntinlupa": "Metro Manila",
            "baguio": "Luzon",
            "angeles": "Luzon",
            "clark": "Luzon",
            "batangas": "Luzon",
            "laguna": "Luzon",
            "cavite": "Luzon",
            "bulacan": "Luzon",
            "pampanga": "Luzon",
            "rizal": "Luzon",
            "legazpi": "Luzon",
            "cebu": "Visayas",
            "cebu city": "Visayas",
            "iloilo": "Visayas",
            "bacolod": "Visayas",
            "tacloban": "Visayas",
            "dumaguete": "Visayas",
            "davao": "Mindanao",
            "cagayan de oro": "Mindanao",
            "general santos": "Mindanao",
            "zamboanga": "Mindanao",
            "butuan": "Mindanao",
        },
    },
    "unit_multipliers": {
        "pc": 1,
        "pcs": 1,
        "piece": 1,
        "pieces": 1,
        "unit": 1,
        "units": 1,
        "set": 1,
        "sets": 1,
        "pair": 2,
        "pairs": 2,
        "dozen": 12,
        "doz": 12,
    },
}

# (id, request text, expected family/color/size filters, should_flag, notes)
raw_tests = [
    (
        "T01",
        "black mesh office chairs",
        ("ErgoMesh Chair", "Black", None),
        False,
        "plain request, exact match",
    ),
    (
        "T02",
        "standing desk 140cm oak",
        ("Electric Standing Desk", "Oak", "140cm"),
        False,
        "size and color given",
    ),
    (
        "T03",
        "white office table 160",
        ("Office Desk Straight", "White", "160cm"),
        False,
        "alias plus bare size number",
    ),
    (
        "T04",
        "L shape desk walnut",
        ("L-Shaped Desk", "Walnut", None),
        True,
        "two sizes possible, should flag",
    ),
    (
        "T05",
        "guest chairs stackable blue",
        ("Visitor Chair Stackable", "Blue", None),
        False,
        "alias match",
    ),
    (
        "T06",
        "filing cabinet 3 drawer gray",
        ("Steel Filing Cabinet", "Gray", "3-drawer"),
        False,
        "size words with a space",
    ),
    (
        "T07",
        "mesh chair w/ headrest gray",
        ("ErgoMesh Chair with Headrest", "Gray", None),
        False,
        "abbreviation",
    ),
    (
        "T08",
        "boss chair brown",
        ("Executive Leather Chair", "Brown", None),
        False,
        "alias only",
    ),
    (
        "T09",
        "conference table for 8",
        ("Conference Table", "Walnut", "8-seater 240cm"),
        False,
        "seat count implies size",
    ),
    (
        "T10",
        "monitor arm dual",
        ("Monitor Arm Dual", "Black", None),
        False,
        "must not pick the single arm",
    ),
    (
        "T11",
        "whiteboard 180x90",
        ("Whiteboard", "White", "180x90"),
        False,
        "must not pick the 120x90 or the stand",
    ),
    (
        "T12",
        "aparador na gray",
        ("Steel Cabinet Swing Door", "Gray", None),
        False,
        "Taglish alias",
    ),
    (
        "T13",
        "sit stand desk",
        ("Electric Standing Desk", None, None),
        True,
        "size and color missing, should flag",
    ),
    ("T14", "ergnomic chair black", ("ErgoMesh Chair", "Black", None), False, "typo"),
    (
        "T15",
        "desk lamp",
        ("Desk Lamp LED", None, None),
        True,
        "color missing, should flag",
    ),
    (
        "T16",
        "waiting area sofa 3 seater gray",
        ("Reception Sofa 3-Seater", "Gray", None),
        False,
        "multi-word attributes",
    ),
    (
        "T17",
        "locker for staff",
        ("Locker 6-Door", None, None),
        True,
        "color missing, should flag",
    ),
    (
        "T18",
        "leather executive chair black",
        ("Executive Leather Chair", "Black", None),
        False,
        "words in a different order",
    ),
    (
        "T19",
        "10 pcs chair mat",
        ("Chair Mat PVC", "Clear", None),
        False,
        "quantity words in the line",
    ),
    ("T20", "table lamp white", ("Desk Lamp LED", "White", None), False, "alias match"),
]

tests = []
for tid, text, (fam, col, size), flag, notes in raw_tests:
    expected = sku_of(fam, col, size)
    assert expected, f"{tid}: no matching product for {fam}/{col}/{size}"
    tests.append(
        {
            "id": tid,
            "text": text,
            "expected_skus": expected,
            "should_flag": flag,
            "notes": notes,
        }
    )

(OUT / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False))
(OUT / "price_rules.json").write_text(json.dumps(price_rules, indent=2))
(OUT / "test_lines.json").write_text(json.dumps(tests, indent=2, ensure_ascii=False))

skus = [p["sku"] for p in catalog]
assert len(skus) == len(set(skus)), "duplicate SKUs"
print(f"products: {len(catalog)}")
for cat in PREFIX:
    print(f"  {cat}: {sum(1 for p in catalog if p['category'] == cat)}")
print(
    f"test lines: {len(tests)} ({sum(t['should_flag'] for t in tests)} should be flagged)"
)
