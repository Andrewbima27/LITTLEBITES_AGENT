from datetime import date
from unittest import TestCase
from app.rule_engine import assess_profile_age


class AgeTests(TestCase):
    def test_month_boundaries(self):
        birth = date(2024, 1, 15)
        for day, months, allowed in [
            (date(2024, 7, 14), 5, False),
            (date(2024, 7, 15), 6, True),
            (date(2024, 10, 15), 9, True),
            (date(2025, 1, 15), 12, True),
            (date(2026, 1, 14), 23, True),
            (date(2026, 1, 15), 24, False),
        ]:
            with self.subTest(day=day):
                age = assess_profile_age(birth, day)
                self.assertEqual(age["months"], months)
                self.assertEqual(age["can_continue"], allowed)
                self.assertFalse(age["medical_safety_confirmed"])

    def test_invalid_and_short_month(self):
        today = date(2025, 2, 28)
        for birth in (None, date(2025, 3, 1)):
            self.assertFalse(assess_profile_age(birth, today)["can_continue"])
        self.assertTrue(assess_profile_age(date(2024, 8, 31), today)["can_continue"])
