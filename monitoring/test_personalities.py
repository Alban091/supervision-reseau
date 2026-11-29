from datetime import timedelta
from unittest import mock

from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from .models import Device, DeviceMessage, StatusChange
from .personalities import PHRASES, format_duration, write_status_message
from .probes import ProbeResult
from .supervision import run_cycle


class PersonalitiesTests(SimpleTestCase):
    def test_durations_are_written_in_words(self):
        self.assertEqual(format_duration(40), "40 secondes")
        self.assertEqual(format_duration(150), "2 minutes")

    def test_every_sentence_contains_the_duration(self):
        for events in PHRASES.values():
            for sentences in events.values():
                for sentence in sentences:
                    self.assertIn("{duration}", sentence)


class StatusMessageTests(TestCase):
    def setUp(self):
        self.now = timezone.now()
        self.printer = Device.objects.create(
            name="printer-01",
            kind=Device.Kind.PRINTER,
            ip_address="10.10.0.13",
            personality=Device.Personality.GRUMPY,
        )

    def test_offline_message_gives_how_long_the_device_has_not_answered(self):
        self.printer.status = Device.Status.OFFLINE

        message = write_status_message(
            self.printer, Device.Status.ONLINE, self.now - timedelta(seconds=40), self.now
        )

        sentences = PHRASES[Device.Personality.GRUMPY]["offline"]
        self.assertIn(message.text, [s.format(duration="40 secondes") for s in sentences])

    def test_back_online_message_gives_the_length_of_the_outage(self):
        change = StatusChange.objects.create(
            device=self.printer, old_status=Device.Status.ONLINE, new_status=Device.Status.OFFLINE
        )
        StatusChange.objects.filter(pk=change.pk).update(changed_at=self.now)
        self.printer.status = Device.Status.ONLINE

        message = write_status_message(
            self.printer, Device.Status.OFFLINE, None, self.now + timedelta(minutes=2)
        )

        sentences = PHRASES[Device.Personality.GRUMPY]["online"]
        self.assertIn(message.text, [s.format(duration="2 minutes") for s in sentences])

    def test_no_message_on_the_first_check(self):
        self.printer.status = Device.Status.ONLINE

        self.assertIsNone(write_status_message(self.printer, Device.Status.UNKNOWN, None, self.now))

    def test_supervision_writes_a_message_when_a_device_goes_offline(self):
        with mock.patch("monitoring.supervision.ping", return_value=ProbeResult(True, 0.4)):
            run_cycle()
        with mock.patch("monitoring.supervision.ping", return_value=ProbeResult(False)):
            run_cycle()
            run_cycle()

        self.assertEqual(DeviceMessage.objects.filter(device=self.printer).count(), 1)
