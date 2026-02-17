# stocks/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.StockListView.as_view(), name="stock_list"),
    path(
        "<str:exchange>/<str:symbol>/",
        views.StockDetailView.as_view(),
        name="stock_detail",
    ),
]
