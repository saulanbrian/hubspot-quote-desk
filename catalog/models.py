from django.db import models


class Product(models.Model):
    sku = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    family = models.CharField(max_length=100)
    category = models.CharField(max_length=100, db_index=True)
    color = models.CharField(max_length=50)
    material = models.CharField(max_length=100)
    size = models.CharField(max_length=50, null=True, blank=True)
    unit = models.CharField(max_length=20)
    price = models.PositiveIntegerField(help_text="Whole PHP pesos")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sku"]

    def __str__(self):
        return f"{self.sku} {self.name}"

    @property
    def search_text(self):
        """Fuzzy-match text, derived exactly the way scripts/generate-catalog.py
        builds it: name + category + color + material + size + aliases, lowercased
        and whitespace-collapsed. Derived rather than stored so it can never go
        stale — aliases are written after the product row exists, on every path
        (API, admin, seed)."""
        parts = [self.name, self.category, self.color, self.material, self.size or ""]
        parts += [a.alias for a in self.aliases.all()]
        return " ".join(" ".join(parts).lower().split())

    @property
    def alias_list(self):
        return [a.alias for a in self.aliases.all()]


class Alias(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="aliases")
    alias = models.CharField(max_length=200)

    class Meta:
        # Insertion order: preserves the alias order from data/catalog.json
        # (and from API requests), which search_text derivation depends on.
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "alias"], name="unique_alias_per_product"
            )
        ]

    def __str__(self):
        return self.alias
