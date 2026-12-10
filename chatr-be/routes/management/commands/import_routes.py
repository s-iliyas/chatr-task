import csv
import json
from collections import defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from routes.models import Route, Stop, Fare

def is_true(v):
    return str(v).lower() in ('true', '1', 'yes', "t")

class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument('folder')
    
    @transaction.atomic
    def handle(self, *args, **options):
        folder = options['folder']

        Fare.objects.all().delete()
        Stop.objects.all().delete()
        Route.objects.all().delete()

        routes = {}

        for row in csv.DictReader(open(f"{folder}/23112026_routes.csv")):
            route = Route.objects.create(
                name=row['name'],
                source_route_id=int(row['route_id']),
                agency=row['agency'],
                is_active=is_true(row['is_active']),
                is_ac=is_true(row['is_ac']),
                num_of_stops=int(row['num_of_stops'])
            )
            routes[(route.source_route_id, route.is_ac)] = route

        stops = []

        for row in csv.DictReader(open(f"{folder}/23112026_stops.csv")):
            for ac in (True, False):
                route = routes.get((int(row["route_id"]), ac))
                if route:
                    stops.append(Stop(
                        route=route,
                        code=row["code"],
                        name=row["name"],
                        latitude=row["latitude"],
                        longitude=row["longitude"],
                        sequence=row["sequence_in_route"],
                    ))
        Stop.objects.bulk_create(stops, batch_size=2000)

        stop_ids = {(s.route_id, s.sequence): s.id for s in Stop.objects.all()}

        fares = []

        for row in csv.DictReader(open(f"{folder}/23112026_stops_pair.csv")):
            route = routes[(int(row["route_id"]), is_true(row["is_ac"]))]
            details = json.loads(row["fare_details"])
            fares.append(Fare(
                route=route,
                start_stop_id=stop_ids[(route.id, int(row["start_sequence"]))],
                end_stop_id=stop_ids[(route.id, int(row["end_sequence"]))],
                amount_paise=details["bf"] * 100,
                raw_fare_details=details,
            ))
        Fare.objects.bulk_create(fares, batch_size=5000)

        print(len(routes), "routes,", len(stops), "stops,", len(fares), "fares")