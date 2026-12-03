from rest_framework import viewsets

from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """Full CRUD: GET/POST /products, GET/PATCH/PUT/DELETE /products/<id>."""

    queryset = Product.objects.prefetch_related("aliases")
    serializer_class = ProductSerializer
