from django.conf.urls.static import static
from django.conf import settings
from resq_aware import views
from django.urls import include, path

urlpatterns = [
  path("safty/", views.SaftyModulesView.as_view()),
  path("safty/info/<str:id>/", views.SaftyModuleInfosView.as_view()),
  
  path("aid/", views.FirstAidModulesView.as_view()),
  path("aid/info/<str:id>/", views.FirstAidInfoModulesView.as_view()),
]
