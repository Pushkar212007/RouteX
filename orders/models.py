from django.conf import settings
from django.db import models
from core.models import Node
# Create your models here.
class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending Assignment"
        ASSIGNED = "ASSIGNED", "Assigned"
        IN_TRANSIT = "IN_TRANSIT", "In Transit"
        DELIVERED = "DELIVERED", "Delivered"
        UNASSIGNABLE = "UNASSIGNABLE", "No Partner Reachable"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    pickup_node = models.ForeignKey(Node, on_delete=models.PROTECT, related_name="+")
    dropoff_node = models.ForeignKey(Node, on_delete=models.PROTECT, related_name="+")
    assigned_partner = models.ForeignKey(
        "partners.DeliveryPartner", null=True, blank=True, on_delete=models.SET_NULL, related_name="orders"
    )
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)

    # Distances/paths computed by Dijkstra, cached at assignment time
    partner_to_pickup_km = models.FloatField(null=True, blank=True)
    pickup_to_dropoff_km = models.FloatField(null=True, blank=True)
    route_node_ids = models.JSONField(default=list, blank=True)  # pickup -> dropoff path

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}: {self.pickup_node} -> {self.dropoff_node} [{self.status}]"