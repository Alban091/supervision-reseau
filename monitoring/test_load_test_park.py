from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Device, Port


class LoadTestParkCommandTests(TestCase):
    def test_loads_the_four_devices_and_their_ports(self):
        call_command("load_test_park", stdout=StringIO())

        self.assertEqual(Device.objects.count(), 4)
        self.assertEqual(Device.objects.get(name="printer-01").ip_address, "10.10.0.13")
        self.assertTrue(Port.objects.filter(device__name="srv-ssh", number=22).exists())

    def test_running_twice_does_not_create_duplicates(self):
        call_command("load_test_park", stdout=StringIO())
        call_command("load_test_park", stdout=StringIO())

        self.assertEqual(Device.objects.count(), 4)
        self.assertEqual(Port.objects.count(), 3)

    def test_existing_inventory_is_left_untouched(self):
        Device.objects.create(name="my-server", kind=Device.Kind.SERVER, ip_address="10.10.0.50")

        call_command("load_test_park", stdout=StringIO())

        self.assertEqual(list(Device.objects.values_list("name", flat=True)), ["my-server"])

    def test_devices_get_different_personalities(self):
        call_command("load_test_park", stdout=StringIO())

        self.assertEqual(
            Device.objects.get(name="printer-01").personality, Device.Personality.GRUMPY
        )
        self.assertEqual(Device.objects.values("personality").distinct().count(), 4)
