from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("new/", views.create_order, name="create"),
    path("", views.order_list, name="list"),
    path("<int:order_id>/", views.order_detail, name="detail"),
]