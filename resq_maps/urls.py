from django.urls import path
from .views import *

urlpatterns = [
    path("path/suggest/", suggest_places_view.SuggestPlacesView.as_view(), name="suggest"),
    path("types/", suggest_places_view.SuggestPlacesView.as_view(), name="types"),
    path("path/route/", suggest_route_view.SuggestClosestRouteView.as_view(), name="closest_route"),
    path("location/track/", location_tracking.LocationTrackingView.as_view()),
]


