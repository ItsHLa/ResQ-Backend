from rest_framework.permissions import BasePermission

class IsEmergencyUser(BasePermission):
    
    def has_permission(self, request, view):
        return request.user.has_role("emergemcy")