from django.urls import path
from . import views

urlpatterns = [
    path("path/suggest/", views.SuggestPlacesView.as_view(), name="suggest"),
    path("types/", views.SuggestPlacesView.as_view(), name="types"),
    path("path/route/", views.SuggestClosestRouteView.as_view(), name="closest_route"),
]


