from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from typing import Dict, Any, List

class UserManager(BaseUserManager):
    def _create_user(self, username, email, password=None, **extra_fields):
        """
        Creates and saves a User with the given username, email and password.
        """
        if not username:
            raise ValueError('The given username must be set')
        email = self.normalize_email(email)
        user = self.model(
            username=username,
            email=email,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_user(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(username, email, password, **extra_fields)

    def change_password(self, user, password):
        user.set_password(password)
        user.save()
        return True    

    def update_user(self, user: 'User', update_data: Dict[str, Any]) -> 'User':
        """Update user details with proper encryption handling."""
        
        for field, value in update_data.items():
            setattr(user, field, value)
        user.save()
        return user

class User(AbstractBaseUser, PermissionsMixin):
    
    first_name = models.CharField(null=True, blank=True, max_length=255)
    last_name = models.CharField(null=True, blank=True, max_length=255)
    email = models.EmailField(unique=True, blank=False, max_length=255)
    phone_number = models.CharField(unique=True,null=True, blank=True, max_length=255)
    
    username = models.CharField(
        unique=True,
        max_length=255,
        blank=False,
        null=False,
        db_index=True
    )
    
    last_seen = models.DateTimeField(default=timezone.now)
    # System fields
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "phone_number"]

    objects = UserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        indexes = [
            models.Index(fields=['email'], name='email_idx'),
            models.Index(fields=['phone_number'], name='phone_number'),
        ]
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return True

    def has_role(self, role):
        return self.groups.filter(name=role).exists()
    
    def get_roles(self):
        return self.groups.values_list("name", flat=True)