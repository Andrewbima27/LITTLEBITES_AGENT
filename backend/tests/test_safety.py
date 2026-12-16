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

    def test_journal_and_saved_response_share_automatic_status(self):
        from datetime import datetime
        from app.schemas import FoodResponseOutput, SavedFoodResponse

        for text, status in [
            ("Tidak mengalami keluhan", "tercatat_tanpa_reaksi"),
            ("Ruam", "perlu_ditinjau"),
            ("Tidak ada ruam", "respons_belum_jelas"),
            ("Sesak napas", "tanda_bahaya_darurat"),
        ]:
            row = FoodResponse(response_id=1, introduction_id=1, recorded_at=datetime.now(),
                               observed_response=text, review_status="belum_ditinjau")
            for schema in (FoodResponseOutput, SavedFoodResponse):
                data = schema.model_validate(row).model_dump()
                self.assertEqual(data["observation_status"], status)
                self.assertEqual(data["review_status"], "belum_ditinjau")
            self.assertEqual(data["emergency_alert"], status == "tanda_bahaya_darurat")

    def test_structured_form_choices_and_conflicting_notes(self):
        for observed, category, notes, expected in [
            ("Tidak ada reaksi", None, "", "tercatat_tanpa_reaksi"),
            ("Ada tanda bahaya", "tanda_bahaya", "", "tanda_bahaya_darurat"),
            ("Belum bisa memastikan", "belum_pasti", "tidak ada reaksi", "respons_belum_jelas"),
            ("Belum bisa memastikan", "belum_pasti", "ruam", "perlu_ditinjau"),
            ("Tidak ada reaksi", None, "sulit bernapas", "tanda_bahaya_darurat"),
            ("Bercak di pipi", "perubahan_kulit", "", "perlu_ditinjau"),
        ]:
            with self.subTest(observed=observed, notes=notes):
                row = FoodResponse(observed_response=observed, symptom_category=category,
                                   caregiver_notes=notes)
                self.assertEqual(classify_food_response(row), expected)
