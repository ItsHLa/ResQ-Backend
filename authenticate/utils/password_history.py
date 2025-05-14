from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.hashers import check_password
from django.db import models
from abc import ABC
from password_validator import PasswordValidator
import logging

from authenticate.models import User
# logging.basicConfig(level=logging.DEBUG)


class PasswordHistory(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="user")
    password_hashed = models.CharField(max_length=250)
    date = models.DateTimeField(auto_now_add=True)
    lock = models.DateTimeField(null = True)
    

class PasswordManager(ABC):
    
    @classmethod
    def check_lock(cls, user):
        password  = PasswordHistory.objects.filter(user = user).order_by('-date').first()
        return timezone.now() > password.lock
    
    @classmethod
    def is_password_in_history(cls,user, new_password):
        passwords = PasswordHistory.objects.filter(user=user)
        for password in passwords :
            if check_password(new_password,password.password_hashed):
                return True
        return False
    
    @classmethod
    def validate_new_password(self, value):
        schema = PasswordValidator()
        schema \
        .min(8) \
        .has().uppercase() \
        .has().lowercase() \
        .has().digits() \
        .has().no().spaces() \
        .has().symbols()
        print("inside", schema.validate(value))
        return schema.validate(value)
    
    
    
    

@receiver(post_save, sender=User)
def save_password_history(sender, instance, created, **kwargs):
    # save the password when user signup or change password after changing it
    if not PasswordHistory.objects.filter(password_hashed = instance.password).exists():
        count = PasswordHistory.objects.filter(user = instance).count()
        
        if(count > 5):
            oldest = PasswordHistory.objects.filter(user=instance).order_by("date").first()
            oldest.delete()
            
        PasswordHistory.objects.create(
                    user=instance,
                    lock =timezone.now()+timezone.timedelta(days=30),
                    password_hashed=instance.password  # Store the old password hash
                )   
        
        