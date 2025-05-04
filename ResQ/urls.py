from django.conf.urls.static import static
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include("authenticate.urls")),
    path('api/profiles/', include("profiles.urls")),
    
    # # Google Login/Signup with Allauth
    # path('api/auth/social/',include('rest_framework_social_oauth2.urls')),
    
    
    path('api/maps/', include("resq_maps.urls")),
    # path('api/alerts/', include("resq_alerts.urls")),
    # path('api/teams/', include("resq_teams.urls")),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
