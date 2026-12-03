from rest_framework import serializers

from .models import Alias, Product


class ProductSerializer(serializers.ModelSerializer):
    aliases = serializers.ListField(
        child=serializers.CharField(allow_blank=True),
        source="alias_list",
        required=False,
        help_text="Replaces all aliases",
    )
    search_text = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "sku",
            "name",
            "family",
            "category",
            "color",
            "material",
            "size",
            "unit",
            "price",
            "aliases",
            "search_text",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_aliases(self, aliases):
        """Trim, collapse internal whitespace, drop blanks, dedupe case-insensitively."""
        seen, cleaned = set(), []
        for value in aliases:
            value = " ".join(value.split())
            if not value or value.lower() in seen:
                continue
            seen.add(value.lower())
            cleaned.append(value)
        return cleaned

    def create(self, validated_data):
        aliases = validated_data.pop("alias_list", [])
        product = Product.objects.create(**validated_data)
        self._write_aliases(product, aliases)
        return product

    def update(self, instance, validated_data):
        aliases = validated_data.pop("alias_list", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if aliases is not None:
            self._write_aliases(instance, aliases)
        return instance

    def _write_aliases(self, product, aliases):
        product.aliases.all().delete()
        Alias.objects.bulk_create(
            [Alias(product=product, alias=value) for value in aliases]
        )
