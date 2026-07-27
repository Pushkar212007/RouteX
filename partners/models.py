from django.conf import settings
from django.db import models
from core.models import Node

# Create your models here.
class DeliveryPartner(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="partner_profile")
    current_node = models.ForeignKey(Node, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    is_available = models.BooleanField(default=False)
    vehicle = models.CharField(max_length=50, default="Bike", blank=True)

    def __str__(self):
        return f"{self.user.username} @ {self.current_node or 'unset'}"