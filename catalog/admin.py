from django.contrib import admin

from .models import Alias, Product


class AliasInline(admin.TabularInline):
    model = Alias
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "color", "price")
    list_filter = ("category",)
    search_fields = ("sku", "name", "family")
    inlines = [AliasInline]
