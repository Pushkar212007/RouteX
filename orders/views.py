import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from core.models import Node
from .models import Order
from .services import assign_nearest_partner

# Create your views here.
@login_required
def create_order(request):
    if request.method == "POST":
        pickup_id = int(request.POST["pickup_node"])
        dropoff_id = int(request.POST["dropoff_node"])
        order = Order.objects.create(
            customer=request.user, pickup_node_id=pickup_id, dropoff_node_id=dropoff_id
        )
        assign_nearest_partner(order)
        return redirect("orders:detail", order_id=order.id)

    return render(request, "orders/create_order.html", {"nodes": Node.objects.all()})


@login_required
def order_list(request):
    if request.user.is_partner:
        orders = Order.objects.filter(assigned_partner__user=request.user)
    else:
        orders = Order.objects.filter(customer=request.user)
    return render(request, "orders/order_list.html", {"orders": orders.select_related("pickup_node", "dropoff_node")})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    nodes_by_id = {n.id: n for n in Node.objects.all()}
    route_coords = [
        [nodes_by_id[nid].latitude, nodes_by_id[nid].longitude]
        for nid in order.route_node_ids if nid in nodes_by_id
    ]
    partner_marker = None
    if order.assigned_partner and order.assigned_partner.current_node:
        pn = order.assigned_partner.current_node
        partner_marker = [pn.latitude, pn.longitude]

    context = {
        "order": order,
        "route_coords_json": json.dumps(route_coords),
        "partner_marker_json": json.dumps(partner_marker),
        "pickup_coords_json": json.dumps([order.pickup_node.latitude, order.pickup_node.longitude]),
        "dropoff_coords_json": json.dumps([order.dropoff_node.latitude, order.dropoff_node.longitude]),
    }
    return render(request, "orders/order_detail.html", context)