# market/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.MarketOverviewView.as_view(), name="market_overview"),
    path(
        "index/<str:symbol>/",
        views.MarketIndexDetailView.as_view(),
        name="index_detail",
    ),
]
