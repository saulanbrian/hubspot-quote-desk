"""Seed the catalog from data/catalog.json.

One-time import of the generated fixture that used to be the runtime data
source. Re-runs are no-ops: migrations run once per database, and the body
also guards against a populated table.
"""

import json
from pathlib import Path

from django.db import migrations


def seed_catalog(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    Alias = apps.get_model("catalog", "Alias")
    if Product.objects.exists():
        return

    path = Path(__file__).resolve().parent.parent.parent / "data" / "catalog.json"
    catalog = json.loads(path.read_text())

    for entry in catalog:
        product = Product.objects.create(
            sku=entry["sku"],
            name=entry["name"],
            family=entry["family"],
            category=entry["category"],
            color=entry["color"],
            material=entry["material"],
            size=entry["size"],
            unit=entry["unit"],
            price=entry["price"],
        )
        Alias.objects.bulk_create(
            [Alias(product=product, alias=alias) for alias in entry["aliases"]]
        )


def unseed_catalog(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    Product.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [migrations.RunPython(seed_catalog, unseed_catalog)]
