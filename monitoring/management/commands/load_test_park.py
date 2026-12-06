from django.core.management.base import BaseCommand
from django.db import transaction

from monitoring.models import Device, Port

# Devices of the Docker test park (parcTest/docker-compose.yml): name, kind, IP, personality and TCP ports.
TEST_PARK = [
    ("srv-web", Device.Kind.SERVER, "10.10.0.10", Device.Personality.DRAMATIC, [(80, "HTTP")]),
    ("srv-ssh", Device.Kind.SERVER, "10.10.0.11", Device.Personality.RELAXED, [(22, "SSH")]),
    ("pc-01", Device.Kind.PC, "10.10.0.12", Device.Personality.SERIOUS, []),
    (
        "printer-01",
        Device.Kind.PRINTER,
        "10.10.0.13",
        Device.Personality.GRUMPY,
        [(9100, "Impression")],
    ),
]


class Command(BaseCommand):
    help = "Fill an empty inventory with the devices of the Docker test park."

    def handle(self, *args, **options):
        # Only on an empty inventory, so devices removed in the admin do not come back
        # at every restart.
        if Device.objects.exists():
            self.stdout.write("Inventory is not empty, test park not loaded.")
            return

        with transaction.atomic():
            for name, kind, ip_address, personality, ports in TEST_PARK:
                device = Device.objects.create(
                    name=name, kind=kind, ip_address=ip_address, personality=personality
                )
                for number, label in ports:
                    Port.objects.create(device=device, number=number, label=label)

        self.stdout.write(f"Test park loaded: {len(TEST_PARK)} devices.")
