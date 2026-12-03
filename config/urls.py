from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("quote-drafts", include("quotes.urls")),
    path("", include("catalog.urls")),
]
