from django.db import models
from django.contrib.auth.signals import user_logged_in,user_logged_out
from authenticate.models import User
from django.dispatch import receiver

from authenticate.utils.ip_address import IPAddress

class AuthAuditManager(models.Manager):
    def audit(self, request, user, action):
        ip = IPAddress.get(request)
        return AuthAuditing.objects.create(
            user =user,
            action=action,
            ip_address = ip    ) 

class AuthAuditing(models.Model):
    user = models.ForeignKey(User, on_delete= models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=50, null=True)
    ip_address = models.GenericIPAddressField(null=True)
    class Meta:
        ordering = ["-created_at"]
        
    objects = AuthAuditManager() 