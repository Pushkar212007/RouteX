"""
Business logic that ties orders to the Dijkstra routing engine.
"""
from django.db import transaction
from core.dijkstra import build_adjacency, shortest_path, nearest_reachable
from partners.models import DeliveryPartner
from .models import Order


def assign_nearest_partner(order: Order):
    """
    Find the available partner whose current_node has the shortest Dijkstra
    distance to the order's pickup_node, assign them, and precompute the
    pickup -> dropoff delivery route.

    Wrapped in a locked transaction: without select_for_update(), two orders
    created at nearly the same instant could both read the same partner as
    available and both assign them (a double-booking race condition). The
    lock forces the second transaction to wait until the first one commits
    the is_available=False change, so it sees the partner as taken.
    """
    adjacency = build_adjacency()

    with transaction.atomic():
        candidates = list(
            DeliveryPartner.objects.select_for_update()
            .filter(is_available=True, current_node__isnull=False)
            .exclude(orders__status__in=[Order.Status.ASSIGNED, Order.Status.IN_TRANSIT])
        )

        candidate_map = {p.current_node_id: p for p in candidates}

        if not candidate_map:
            order.status = Order.Status.UNASSIGNABLE
            order.save()
            return order

        best_node_id, dist_to_pickup, _ = nearest_reachable(
            candidate_map.keys(), order.pickup_node_id, adjacency
        )

        if best_node_id is None:
            order.status = Order.Status.UNASSIGNABLE
            order.save()
            return order

        partner = candidate_map[best_node_id]
        delivery_dist, delivery_path = shortest_path(
            order.pickup_node_id, order.dropoff_node_id, adjacency
        )

        order.assigned_partner = partner
        order.partner_to_pickup_km = dist_to_pickup
        order.pickup_to_dropoff_km = delivery_dist
        order.route_node_ids = delivery_path
        order.status = Order.Status.ASSIGNED if delivery_dist is not None else Order.Status.UNASSIGNABLE
        order.save()

        partner.is_available = False
        partner.save()

    return order
