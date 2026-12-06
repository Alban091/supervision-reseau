from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError
from django.template import response
from django.test import TestCase

from .models import Device, DeviceMessage, Port, StatusChange


class EnsureAdminCommandTests(TestCase):
    def test_creates_default_admin(self):
        call_command("ensure_admin", stdout=StringIO())

        admin = get_user_model().objects.get(username="admin")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password("projetinfo1A"))

    def test_running_twice_keeps_a_single_admin(self):
        call_command("ensure_admin", stdout=StringIO())
        call_command("ensure_admin", stdout=StringIO())

        self.assertEqual(get_user_model().objects.filter(username="admin").count(), 1)


class HealthViewTests(TestCase):
    def test_health_returns_ok(self):
        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class DeviceModelTests(TestCase):
    def test_new_device_starts_with_unknown_status(self):
        device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )

        self.assertEqual(device.status, Device.Status.UNKNOWN)
        self.assertEqual(device.consecutive_failures, 0)
        self.assertEqual(str(device), "srv-web (10.10.0.10)")

    def test_same_port_cannot_be_added_twice_to_a_device(self):
        device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )
        Port.objects.create(device=device, number=80, label="HTTP")

        with self.assertRaises(IntegrityError):
            Port.objects.create(device=device, number=80, label="HTTP")


class AdminPagesTests(TestCase):
    def setUp(self):
        call_command("ensure_admin", stdout=StringIO())
        self.client.login(username="admin", password="projetinfo1A")
        device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )
        StatusChange.objects.create(
            device=device, old_status=Device.Status.UNKNOWN, new_status=Device.Status.ONLINE
        )

    def test_device_list_page_loads(self):
        response = self.client.get("/admin/monitoring/device/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "srv-web")

    def test_history_page_loads(self):
        response = self.client.get("/admin/monitoring/statuschange/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "srv-web")


class HomeViewTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="zak", password="test")
        self.client.force_login(user)

    def test_home_page_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "index.html")

    def test_home_page_lists_devices(self):
        Device.objects.create(name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10")

        response = self.client.get("/")

        self.assertContains(response, "srv-web")

    def test_home_page_query_count(self):
        for i in range(3):
            device = Device.objects.create(
                name=f"device-{i}", kind=Device.Kind.SERVER, ip_address=f"10.10.0.{i + 1}"
            )
            Port.objects.create(device=device, number=80)

        # 2 queries for the session and the user, 2 for the devices and their ports.
        with self.assertNumQueries(4):
            self.client.get("/")

    def test_home_page_shows_port_state(self):
        device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )
        Port.objects.create(device=device, number=80, label="HTTP", is_open=False)

        response = self.client.get("/")

        self.assertContains(response, "80 HTTP")
        self.assertContains(response, "bg-danger")


class AccessControlTests(TestCase):
    def test_anonymous_user_redirected(self):
        response = self.client.get("/")

        self.assertRedirects(response, "/login/?next=/")

    def test_anonymous_user_cannot_see_device_detail(self):
        device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )

        response = self.client.get(f"/device/{device.id}/")

        self.assertRedirects(response, f"/login/?next=/device/{device.id}/")


class DeviceDetailViewTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="zak", password="test")
        self.client.force_login(user)
        self.device = Device.objects.create(
            name="srv-web", kind=Device.Kind.SERVER, ip_address="10.10.0.10"
        )

    def test_detail_page_shows_device(self):
        Port.objects.create(device=self.device, number=80, label="HTTP", is_open=True)

        response = self.client.get(f"/device/{self.device.id}/")

        self.assertContains(response, "srv-web")
        self.assertContains(response, "HTTP")

    def test_unknown_device_returns_404(self):
        response = self.client.get("/device/999/")

        self.assertEqual(response.status_code, 404)

    def test_status_shows_history(self):
        StatusChange.objects.create(
            device=self.device, old_status=Device.Status.ONLINE, new_status=Device.Status.OFFLINE
        )

        response = self.client.get(f"/device/{self.device.id}/status/")

        self.assertContains(response, "Hors ligne")
        self.assertTemplateNotUsed(response, "base.html")

    def test_status_shows_device_messages(self):
        DeviceMessage.objects.create(device=self.device, text="Je suis de retour.")

        response = self.client.get(f"/device/{self.device.id}/status/")

        self.assertContains(response, "Je suis de retour.")

    def test_device_answers_a_question(self):
        response = self.client.get(f"/device/{self.device.id}/ask/status/")

        self.assertContains(response, "Je suis inconnu.")
        self.assertTemplateNotUsed(response, "base.html")

    def test_unknown_question_returns_404(self):
        response = self.client.get(f"/device/{self.device.id}/ask/nimportequoi/")

        self.assertEqual(response.status_code, 404)
