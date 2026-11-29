from django.test import SimpleTestCase

from .personalities import PHRASES, format_duration


class PersonalitiesTests(SimpleTestCase):
    def test_durations_are_written_in_words(self):
        self.assertEqual(format_duration(40), "40 secondes")
        self.assertEqual(format_duration(150), "2 minutes")

    def test_every_sentence_contains_the_duration(self):
        for events in PHRASES.values():
            for sentences in events.values():
                for sentence in sentences:
                    self.assertIn("{duration}", sentence)
