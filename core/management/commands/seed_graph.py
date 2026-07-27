from django.core.management.base import BaseCommand
from core.models import Node, Edge

# A small demo city graph: (name, lat, lng)
NODES = [
    ("Central Hub", 16.5062, 80.6480),
    ("MG Road Junction", 16.5100, 80.6350),
    ("Benz Circle", 16.5000, 80.6520),
    ("Governorpet", 16.5150, 80.6200),
    ("Auto Nagar", 16.4800, 80.6600),
    ("Patamata", 16.5150, 80.6550),
    ("Gunadala", 16.5300, 80.6400),
    ("Ramavarappadu", 16.4700, 80.6200),
    ("Poranki", 16.4650, 80.6550),
    ("One Town", 16.5200, 80.6150),
]

# (from, to, distance_km)
EDGES = [
    ("Central Hub", "MG Road Junction", 2.1),
    ("Central Hub", "Benz Circle", 1.8),
    ("Central Hub", "Gunadala", 3.4),
    ("MG Road Junction", "Governorpet", 2.5),
    ("MG Road Junction", "One Town", 3.0),
    ("Governorpet", "One Town", 1.6),
    ("Benz Circle", "Patamata", 2.2),
    ("Benz Circle", "Auto Nagar", 4.0),
    ("Auto Nagar", "Ramavarappadu", 3.1),
    ("Auto Nagar", "Poranki", 2.8),
    ("Ramavarappadu", "Poranki", 2.0),
    ("Gunadala", "Patamata", 2.9),
    ("Gunadala", "One Town", 4.2),
    ("Patamata", "One Town", 5.0),
]

class Command(BaseCommand):
    help = "Seeds a demo city graph of Nodes and Edges for the routing engine."

    def handle(self, *args, **options):
        node_objs = {}
        for name, lat, lng in NODES:
            node, created = Node.objects.get_or_create(
                name=name, defaults={"latitude": lat, "longitude": lng}
            )
            node_objs[name] = node
            if created:
                self.stdout.write(f"Created node: {name}")

        for a, b, weight in EDGES:
            edge, created = Edge.objects.get_or_create(
                from_node=node_objs[a], to_node=node_objs[b],
                defaults={"weight_km": weight, "bidirectional": True},
            )
            if created:
                self.stdout.write(f"Created edge: {a} <-> {b} ({weight} km)")

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {Node.objects.count()} nodes, {Edge.objects.count()} edges."
        ))