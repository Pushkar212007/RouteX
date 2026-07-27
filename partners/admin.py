from django.contrib import admin
from .models import DeliveryPartner
# Register your models here.
@admin.register(DeliveryPartner)
class DeliveryPartnerAdmin(admin.ModelAdmin):
    list_display = ("user", "current_node", "is_available", "vehicle")
    list_filter = ("is_available", "vehicle")