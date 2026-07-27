# RouteX — Dijkstra-Based Delivery Partner Routing

A Django web app that assigns delivery orders to the nearest available partner
and computes the shortest delivery route using **Dijkstra's algorithm** over a
weighted road graph, rendered live on a Leaflet/OpenStreetMap.

## How it works

- `core` app models the road network as a graph: `Node` (an intersection/hub
  with lat/lng) and `Edge` (a weighted road segment between two nodes).
- `core/dijkstra.py` implements Dijkstra's algorithm with a binary heap
  (`heapq`), independent of Django's ORM in the hot loop — the adjacency list
  is built once per request from the DB.
- When a customer places an order, `orders/services.py::assign_nearest_partner`:
  1. Runs Dijkstra from **every available partner's current node** to the
     order's pickup node.
  2. Picks the partner with the smallest shortest-path distance (not
     straight-line/haversine distance — actual road-graph distance).
  3. Runs Dijkstra again from pickup → drop-off to get the delivery route.
  4. Caches the distances and the full path (list of node ids) on the `Order`.
- The order detail page decodes that path into lat/lng coordinates and draws
  it as a polyline on a Leaflet map, alongside pickup/drop-off/partner markers.

## Roles

- **Customer** — places orders, tracks them on the map.
- **Delivery Partner** — toggles availability, updates current location,
  advances order status (Assigned → In Transit → Delivered).
- **Admin** — Django admin at `/admin/` to manage the road graph (`Node`,
  `Edge`), partners, and orders directly.

## Known limitations / design notes

- **Route visualization**: the "Route distance" figure is always computed by our own Dijkstra engine over the RouteX graph (`core/dijkstra.py`) — that's the authoritative number used for partner assignment. The line drawn on the map is separately snapped to real roads via [OSRM](https://project-osrm.org/)'s free public demo routing server, purely for visualization. That's a rate-limited demo service (not for production traffic) — if it's ever unreachable, the map falls back to a dashed straight line connecting the graph hops instead.
- **Concurrency**: `assign_nearest_partner` wraps candidate selection in `transaction.atomic()` with `select_for_update()` to prevent two simultaneous orders from double-booking the same partner. On SQLite (the dev default) this mostly rides on SQLite's own whole-database write lock; the row-level lock is what actually matters once you're on Postgres/MySQL in production.
- **State-changing views are POST-only**: order creation and partner status updates (`update_order_status`) both reject GET requests (`@require_POST` / explicit method checks), so visiting a URL directly can't mutate data.
- **Authorization**: `update_order_status` scopes to `assigned_partner=profile` (the logged-in partner's own profile), so one partner can never modify another partner's orders — verified to return `404`, not a silent success.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate          # venv\Scripts\activate on Windows
pip install -r requirements.txt

python manage.py migrate          # migrations are included, this creates all tables
python manage.py seed_graph       # populates a demo city graph
python manage.py createsuperuser  # optional, for /admin/

python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

- Sign up as a **Delivery Partner**, then go to your dashboard, set a
  **current location**, and toggle **Available**.
- Sign up (or log in) as a **Customer**, place a **New order** picking a
  pickup and drop-off node.
- The order is instantly assigned to whichever available partner is
  Dijkstra-closest to the pickup point, and the route renders on the map.

## Extending the graph

Edit `core/management/commands/seed_graph.py` to add your own city's nodes
(real lat/lng) and edges (real road distances), or manage them directly at
`/admin/core/node/` and `/admin/core/edge/` — no code changes needed, the
Dijkstra engine reads the graph fresh from the DB every time.

## Project layout

```
routex/
├── accounts/   # custom User model (role: ADMIN/PARTNER/CUSTOMER), auth views
├── core/       # Node/Edge graph models + Dijkstra engine + seed command
├── partners/   # DeliveryPartner profile, dashboard, availability/location
├── orders/     # Order model, nearest-partner assignment service, views
├── templates/  # base.html + per-app templates (Leaflet map on order detail)
└── static/js/
```
