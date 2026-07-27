"""
Dijkstra's shortest-path engine over the Node/Edge graph.

build_adjacency() loads the graph once from the DB into a plain dict so the
algorithm itself has no ORM overhead in the hot loop.
"""
import heapq
from .models import Node, Edge


def build_adjacency():
    """Return {node_id: [(neighbor_id, weight), ...]} for the whole graph."""
    adjacency = {node.id: [] for node in Node.objects.all()}
    for edge in Edge.objects.select_related("from_node", "to_node").all():
        adjacency.setdefault(edge.from_node_id, []).append((edge.to_node_id, edge.weight_km))
        if edge.bidirectional:
            adjacency.setdefault(edge.to_node_id, []).append((edge.from_node_id, edge.weight_km))
    return adjacency


def dijkstra(adjacency, source_id):
    """
    Classic Dijkstra with a binary heap.
    Returns (dist, prev) where dist[node_id] = shortest distance from source,
    prev[node_id] = previous node id on the shortest path (for reconstruction).
    """
    source_id = int(source_id)
    dist = {source_id: 0.0}
    prev = {}
    visited = set()
    heap = [(0.0, source_id)]

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)

        for v, w in adjacency.get(u, []):
            if v in visited:
                continue
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))

    return dist, prev


def shortest_path(source_id, target_id, adjacency=None):
    """
    Returns (distance_km, [node_id, node_id, ...]) for the shortest path
    from source_id to target_id, or (None, []) if unreachable.
    """
    source_id = int(source_id)
    target_id = int(target_id)

    if adjacency is None:
        adjacency = build_adjacency()

    dist, prev = dijkstra(adjacency, source_id)

    if target_id not in dist:
        return None, []

    path = [target_id]
    while path[-1] != source_id:
        path.append(prev[path[-1]])
    path.reverse()

    return dist[target_id], path


def nearest_reachable(source_ids, target_id, adjacency=None):
    """
    Given several candidate source node ids (e.g. available partners' current
    locations), find which one has the shortest Dijkstra distance to target_id.
    Returns (best_source_id, distance_km, path) or (None, None, []) if none reach it.
    """
    target_id = int(target_id)

    if adjacency is None:
        adjacency = build_adjacency()

    best_source, best_dist, best_path = None, None, []
    for source_id in source_ids:
        d, path = shortest_path(source_id, target_id, adjacency)
        if d is not None and (best_dist is None or d < best_dist):
            best_source, best_dist, best_path = int(source_id), d, path

    return best_source, best_dist, best_path
