from django.urls import path
from . import views

urlpatterns = [
    path("path/suggest/<str:place>/", views.SuggestPlacesView.as_view(), name="suggest_schools"),
]


