from django.db import models

# Create your models here.
class Node(models.Model):
    """A point on the map graph: intersection, hub, or address."""
    name = models.CharField(max_length=120, unique=True)
    latitude = models.FloatField()
    longitude = models.FloatField()

    def __str__(self):
        return self.name


class Edge(models.Model):
    """A weighted road segment between two Nodes. Bidirectional by default."""
    from_node = models.ForeignKey(Node, related_name="edges_from", on_delete=models.CASCADE)
    to_node = models.ForeignKey(Node, related_name="edges_to", on_delete=models.CASCADE)
    weight_km = models.FloatField(help_text="Road distance in kilometers")
    bidirectional = models.BooleanField(default=True)

    class Meta:
        unique_together = ("from_node", "to_node")

    def __str__(self):
        arrow = "<->" if self.bidirectional else "->"
        return f"{self.from_node} {arrow} {self.to_node} ({self.weight_km} km)"