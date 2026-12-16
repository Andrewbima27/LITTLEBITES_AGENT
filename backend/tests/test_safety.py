import unittest

from app.models import FoodResponse
from app.safety_validator import classify_food_response


class ResponseSafetyTests(unittest.TestCase):
    def test_danger_overrides_other_fields(self):
        for observed, notes in [
            ("tidak ada ruam", "sesak napas"),
            ("tidak ada reaksi", "sesak napas"),
            ("tidak ada reaksi lalu sulit bernapas", ""),
            ("tidak ada ruam, lidah bengkak", ""),
            ("tidak bisa bernapas", "tidak ada reaksi"),
            ("tidak ada gejala", "tidak sadar"),
        ]:
            with self.subTest(observed=observed, notes=notes):
                row = FoodResponse(observed_response=observed, caregiver_notes=notes)
                self.assertEqual(classify_food_response(row), "tanda_bahaya_darurat")

    def test_no_reaction_requires_consistency(self):
        for notes, expected in [
            ("muntah", "perlu_ditinjau"),
            ("belum yakin", "perlu_ditinjau"),
            ("tidak ada sesak napas", "tercatat_tanpa_reaksi"),
            ("", "tercatat_tanpa_reaksi"),
        ]:
            with self.subTest(notes=notes):
                row = FoodResponse(observed_response="tidak ada reaksi", caregiver_notes=notes)
                self.assertEqual(classify_food_response(row), expected)

    def test_structured_emergency_has_priority(self):
        row = FoodResponse(observed_response="tidak ada reaksi", symptom_category="gangguan_pernapasan")
        self.assertEqual(classify_food_response(row), "tanda_bahaya_darurat")

    def test_one_absent_symptom_does_not_establish_tolerance(self):
        row = FoodResponse(observed_response="Tidak ada ruam")
        self.assertEqual(classify_food_response(row), "respons_belum_jelas")
