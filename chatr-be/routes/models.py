from django.db import models

# Create your models here.
class Route(models.Model):
    source_route_id = models.IntegerField(blank=True, null=True)
    name = models.TextField(blank=True)
    agency = models.TextField(blank=True)
    is_ac = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    num_of_stops = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Stop(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='stops')
    code = models.CharField(blank=True)
    name = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    sequence = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Fare(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='fares')
    start_stop = models.ForeignKey(Stop, on_delete=models.CASCADE, related_name='fares_from')
    end_stop = models.ForeignKey(Stop, on_delete=models.CASCADE, related_name='fares_to')
    amount_paise = models.IntegerField(default=0)
    raw_fare_details = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.start_stop} -> {self.end_stop}'