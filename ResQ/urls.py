from django.conf.urls.static import static
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Auth System
    path('api/auth/', include("authenticate.urls")),
    
    # Profile Managment 
    path('api/profiles/', include("profiles.urls")),
    
    # Earthquacks Alerts 
    path('api/alerts/', include("resq_alerts.urls")),
    
    #ResQ Aware
    path('api/aware/', include("resq_aware.urls")),
    
    # ResQ Maps
    path('api/maps/', include("resq_maps.urls")),
    
    
    # # Google Login/Signup with Allauth
    # path('api/auth/social/',include('rest_framework_social_oauth2.urls')),
    
    
    
    
]+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
