from django.contrib.auth.models import  PermissionsMixin
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager
from django.db import models



# Create your models here.


class UserManager(BaseUserManager):
    
    def _create_user(self, username, email, phone_number, password):
        """Create and return a user with an email, username, phone number, and password."""
        if not email:
            raise ValueError('Users must have an email address')
        if not username:
            raise ValueError('Users must have a username')

        user = self.model(
            # Normalize email to lowercase
            email=self.normalize_email(email),  
            username=username,
            phone_number=phone_number
        )
        # Hash the password
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create(self, username, email, phone_number, password):
        """Create and return a superuser with an email, username, phone number, and password."""
        user = self._create_user(
            username=username,
            email=email,
            phone_number=phone_number,
            password=password
        )
        return user

    def create_superuser(self, username, email, phone_number, password):
        """Create and return a superuser with an email, username, phone number, and password."""
        user = self._create_user(
            username=username,
            email=email,
            phone_number=phone_number,
            password=password
        )
        user.is_admin = True
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user
    
    def update_user(self,user, data):
        user.username = data.get('username',user.username)
        user.email = data.get('email',user.email)
        user.phone_number = data.get('phone_number',user.phone_number)
        user.save()
        return user
        
class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=50)
    email = models.EmailField(unique = True,blank=False)
    phone_number = models.CharField(max_length= 50 ,null=True, blank=True , unique = True,)
    date_joined = models.DateTimeField(auto_now_add=True,verbose_name='date_joined')
    last_login = models.DateTimeField(auto_now=True,verbose_name='last_login')
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username","phone_number"]
    
    objects = UserManager()
    
    
    def __str__(self):
        return self.username
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    def has_module_perms(self, perm, obj=None):
        return True
    def has_role(self,role):
        return self.groups.filter(name=role).exists()
 