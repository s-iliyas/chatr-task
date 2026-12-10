from rest_framework.test import APITestCase

from accounts.models import User
from routes.models import Route, Stop, Fare


class BaseTestCase(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.rahul = User.objects.create_user(username="rahul", email="rahul@example.com", password="Pass@12345")
        cls.priya = User.objects.create_user(username="priya", email="priya@example.com", password="Pass@12345")

        cls.route = Route.objects.create(name="401", agency="DTC", num_of_stops=3)
        cls.other_route = Route.objects.create(name="402", agency="DTC", num_of_stops=1)

        cls.kashmere_gate = Stop.objects.create(route=cls.route, code="KG01", name="Kashmere Gate", latitude=28.6675, longitude=77.2285, sequence=1)
        cls.red_fort = Stop.objects.create(route=cls.route, code="RF02", name="Red Fort", latitude=28.6562, longitude=77.2410, sequence=2)
        cls.connaught_place = Stop.objects.create(route=cls.route, code="CP03", name="Connaught Place", latitude=28.6315, longitude=77.2167, sequence=3)
        cls.dwarka = Stop.objects.create(route=cls.other_route, code="DW01", name="Dwarka Sector 21", latitude=28.5521, longitude=77.0587, sequence=1)

        Fare.objects.create(route=cls.route, start_stop=cls.kashmere_gate, end_stop=cls.red_fort, amount_paise=1000)
        Fare.objects.create(route=cls.route, start_stop=cls.kashmere_gate, end_stop=cls.connaught_place, amount_paise=2500)

    def login_as(self, user):
        self.client.force_authenticate(user=user)

    def make_payload(self, start, end):
        return {
            "route": self.route.id,
            "boarding_stop": start.id,
            "destination_stop": end.id,
        }
