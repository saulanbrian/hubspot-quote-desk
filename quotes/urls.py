from django.urls import path

from .views import QuoteDraftView

urlpatterns = [path("", QuoteDraftView.as_view())]
