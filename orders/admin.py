from django.contrib import admin
from .models import Order
# Register your models here.
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "pickup_node", "dropoff_node", "assigned_partner", "status", "pickup_to_dropoff_km")
    list_filter = ("status",)