from django.db import models
from django.contrib.auth.models import AbstractUser,BaseUserManager

# Create your models here.

class UserManager(BaseUserManager):

    def create_user(self,email, full_name, password=None, **extra_fields):

        if not email:
            raise ValueError("The Email field must be set")
        if not full_name:
            raise ValueError("The Full Name field must be set")

        email = self.normalize_email(email)

        user = self.model(email=email,full_name=full_name,**extra_fields)

        user.set_password(password)

        user.save(using=self._db)

        return user

    def create_superuser(self,email, full_name, password=None, **extra_fields):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role",User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if extra_fields.get("role") != User.Role.ADMIN:
            raise ValueError("The Role should be Admin for the Superuser")
        
        return self.create_user(email,full_name,password,**extra_fields)
    

class User(AbstractUser):
    
    class Role(models.TextChoices):
        USER = "user", "User"
        ADMIN = "admin", "Admin"

    username = None

    email = models.EmailField(unique=True)

    full_name = models.CharField(max_length=100)

    role = models.CharField(max_length=20, choices=Role.choices,default=Role.USER)

    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return self.full_name




