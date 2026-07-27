from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from core.models import Node
from orders.models import Order
from .models import DeliveryPartner
# Create your views here.
@login_required
def dashboard(request):
    profile = get_object_or_404(DeliveryPartner, user=request.user)

    if request.method == "POST":
        if "toggle_availability" in request.POST:
            profile.is_available = not profile.is_available
            profile.save()
        elif "current_node" in request.POST:
            raw = request.POST["current_node"]
            profile.current_node_id = int(raw) if raw else None
            profile.save()
        return redirect("partners:dashboard")

    active_orders = Order.objects.filter(
        assigned_partner=profile, status__in=[Order.Status.ASSIGNED, Order.Status.IN_TRANSIT]
    ).select_related("pickup_node", "dropoff_node")
    past_orders = Order.objects.filter(
        assigned_partner=profile, status=Order.Status.DELIVERED
    ).select_related("pickup_node", "dropoff_node")[:10]

    return render(request, "partners/dashboard.html", {
        "profile": profile,
        "nodes": Node.objects.all(),
        "active_orders": active_orders,
        "past_orders": past_orders,
    })

@login_required
@require_POST
def update_order_status(request, order_id, new_status):
    """
    POST-only: this changes state (order status, partner availability), so a
    GET request must never be able to trigger it. Also scoped to the logged-in
    partner's own orders via assigned_partner=profile, so one partner can't
    touch another partner's deliveries.
    """
    profile = get_object_or_404(DeliveryPartner, user=request.user)
    order = get_object_or_404(Order, id=order_id, assigned_partner=profile)
    if new_status in dict(Order.Status.choices):
        order.status = new_status
        order.save()
        if new_status == Order.Status.DELIVERED:
            profile.current_node = order.dropoff_node
            profile.is_available = True
            profile.save()
    return redirect("partners:dashboard")