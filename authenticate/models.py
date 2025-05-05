from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from typing import Dict, Any, List
from utils.encryption_helper import EncryptorHelper
    
class UserManager(BaseUserManager):
    
    def _encrypt_user_data(self, data: Dict[str, Any], fields: List[str]) -> Dict[str, Any]:
        """Encrypt specified fields in the user data if encryption is enabled."""
        if not settings.ENCRYPTON:
            return data
            
        encryptor = EncryptorHelper()
        encrypted_data = data.copy()
        
        for field in fields:
            if field in encrypted_data and encrypted_data[field]:
                encrypted_data[field] = encryptor.encrypt_data(encrypted_data[field])
        
        return encrypted_data
        
    def _validate_required_fields(self, data: Dict[str, Any]) -> None:
        """Validate required fields for user creation."""
        required_fields = ['username', 'email', 'phone_number', 'password']
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f'Missing required fields: {", ".join(missing_fields)}')

    def _create_user(self, data: Dict[str, Any], is_superuser: bool = False) -> 'User':
        """Internal method for user creation with encrypted data."""

        self._validate_required_fields(data)
        
        # Create a copy to avoid modifying original data
        user_data = data.copy()
        password = user_data.pop('password')
        print(user_data)
        # Normalize and process email
        user_data['email'] = self.normalize_email(user_data['email'])
        
        # Encrypt sensitive fields
        encrypted_data = self._encrypt_user_data(
            data=user_data,
            fields=['first_name', 'last_name', 'email', 'phone_number']
        )
        
        # Create user instance
        user = self.model(
            first_name=encrypted_data.get('first_name'),
            last_name=encrypted_data.get('last_name'),
            email=encrypted_data['email'],  
            username=encrypted_data['username'],  
            phone_number=encrypted_data.get('phone_number'),
            is_superuser=is_superuser,
            is_staff=is_superuser,
        )
        
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, data: Dict[str, Any], **kwargs) -> 'User':
        """Create and save a regular user with encrypted personal data."""
        return self._create_user(data=data)

    def create_superuser(self, data: Dict[str, Any], **kwargs) -> 'User':
        """Create and save a superuser with encrypted personal data."""
        
        return self._create_user(data=data, is_superuser=True)

    def update_user(self, user: 'User', update_data: Dict[str, Any]) -> 'User':
        """Update user details with proper encryption handling."""
        update_data = self._encrypt_user_data(data=update_data, fields=['first_name', 'last_name', 'email', 'phone_number'])     
        for field, value in update_data.items():
            setattr(user, field, value)
        user.save()
        return user
    
    def change_password(self, user, password):
        user.set_password(password)
        user.save()
        return True


class User(AbstractBaseUser, PermissionsMixin):
    # Encrypted personal data
    first_name = models.CharField(null=True, blank=True, max_length=255)
    last_name = models.CharField(null=True, blank=True, max_length=255)
    email = models.CharField(unique=True, blank=False, max_length=255)
    phone_number = models.CharField(unique=True,null=True, blank=True, max_length=255)
    
    # Non-encrypted fields
    username = models.CharField(
        unique=True,
        max_length=255,
        blank=False,
        null=False,
        db_index=True
    )
    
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