# watchlist/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.WatchlistListView.as_view(), name="watchlist_list"),
    path("<int:pk>/", views.WatchlistDetailView.as_view(), name="watchlist_detail"),
    path("create/", views.WatchlistCreateView.as_view(), name="watchlist_create"),
    path(
        "<int:pk>/edit/", views.WatchlistUpdateView.as_view(), name="watchlist_update"
    ),
    path(
        "<int:pk>/delete/", views.WatchlistDeleteView.as_view(), name="watchlist_delete"
    ),
    path("add/", views.add_to_watchlist, name="add_to_watchlist"),
    path("remove/", views.remove_from_watchlist, name="remove_from_watchlist"),
    # path("alert/create/", views.create_alert, name="create_alert"),
    # path("alert/delete/", views.delete_alert, name="delete_alert"),
]
