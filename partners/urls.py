from django.urls import path
from . import views

app_name = "partners"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("order/<int:order_id>/status/<str:new_status>/", views.update_order_status, name="update_order_status"),
]