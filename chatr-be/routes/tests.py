from core.test_utils import BaseTestCase


class FareLookupTests(BaseTestCase):

    def setUp(self):
        self.login_as(self.rahul)

    def get_fare(self, start, end):
        return self.client.get("/api/fares/", {
            "route": self.route.id,
            "boarding_stop": start.id,
            "destination_stop": end.id,
        })

    def test_fare_a_to_b(self):
        response = self.get_fare(self.kashmere_gate, self.red_fort)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["amount_paise"], 1000)

    def test_fare_not_found(self):
        response = self.get_fare(self.red_fort, self.connaught_place)
        self.assertEqual(response.status_code, 404)

    def test_reverse_order(self):
        response = self.get_fare(self.red_fort, self.kashmere_gate)
        self.assertEqual(response.status_code, 400)

    def test_same_stop(self):
        response = self.get_fare(self.kashmere_gate, self.kashmere_gate)
        self.assertEqual(response.status_code, 400)

    def test_stop_not_on_route(self):
        response = self.get_fare(self.kashmere_gate, self.dwarka)
        self.assertEqual(response.status_code, 400)