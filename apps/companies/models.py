from django.db import models
from django.conf import settings


# Create your models here.

class Company(models.Model):

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name="companies")

    name = models.CharField(max_length=255)

    city = models.CharField(max_length=255)

    website = models.URLField(blank=True)

    industry = models.CharField(max_length=255)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.name

    class Meta:

        unique_together = [("owner", "name")]

        ordering = ["-created_at"]









    










