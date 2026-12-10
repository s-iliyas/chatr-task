from bookings.models import Booking
from core.test_utils import BaseTestCase


class BookingCreateTests(BaseTestCase):

    def setUp(self):
        self.login_as(self.rahul)

    def test_create_booking(self):
        data = self.make_payload(self.kashmere_gate, self.connaught_place)
        response = self.client.post("/api/bookings/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["fare_paise"], 2500)
        self.assertEqual(response.data["status"], "PENDING")
        booking = Booking.objects.get(reference=response.data["reference"])
        self.assertEqual(booking.user, self.rahul)

    def test_reverse_order(self):
        data = self.make_payload(self.red_fort, self.kashmere_gate)
        response = self.client.post("/api/bookings/", data, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

    def test_stop_not_on_route(self):
        data = self.make_payload(self.kashmere_gate, self.dwarka)
        response = self.client.post("/api/bookings/", data, format="json")
        self.assertEqual(response.status_code, 400)

    def test_no_fare_for_stops(self):
        data = self.make_payload(self.red_fort, self.connaught_place)
        response = self.client.post("/api/bookings/", data, format="json")
        self.assertEqual(response.status_code, 400)


class BookingOwnershipTests(BaseTestCase):

    def setUp(self):
        self.booking = Booking.objects.create(
            user=self.rahul,
            route=self.route,
            boarding_stop=self.kashmere_gate,
            destination_stop=self.red_fort,
            fare_paise=1000,
        )

    def test_owner_can_see_booking(self):
        self.login_as(self.rahul)
        response = self.client.get("/api/bookings/" + str(self.booking.reference) + "/")
        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_see_booking(self):
        self.login_as(self.priya)
        response = self.client.get("/api/bookings/" + str(self.booking.reference) + "/")
        self.assertEqual(response.status_code, 404)