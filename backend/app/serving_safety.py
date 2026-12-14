"""Pemeriksaan deterministik satu sajian. Tidak menerima skor pencarian atau gizi."""
from app.safety_validator import EMERGENCY_ACTION
from app.search_engine import food_search_engine

# Referensi edukasi. Belum ada pasangan protein yang disahkan untuk aturan klinis.
SOURCES = {
    "EAACI · rekomendasi 1–2": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11724237/",
    "NHS · alergi pangan": "https://www.nhs.uk/best-start-in-life/baby/weaning/safe-weaning/food-allergies/",
    "CDC · kesiapan": "https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/when-what-and-how-to-introduce-solid-foods.html",
    "CDC · tersedak": "https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/choking-hazards.html",
}
FISH_SOURCE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7830012/"
MERCURY_SOURCE = "https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/foods-and-drinks-to-avoid-or-limit.html"
# Kunci komoditas untuk pengingat edukatif saja. Tidak menentukan alergi silang.
FISH = {"Ikan Bandeng", "Ikan Kembung", "Ikan Lele", "Ikan Mujair", "Ikan Tongkol", "Ikan Tuna"}


def serving_note(name, history, precautions):
    """Informasi literatur dan cara penyajian, tanpa inferensi pasangan spesies."""
    concerns = {r["food_name"] for r in history.values() if r["status"] == "perlu_ditinjau"}
    concerns.update(p["food_name"] for p in precautions.values())
    if name in FISH and concerns & FISH:
        return {
            "message": (
                "Ada catatan yang perlu ditinjau pada " + ", ".join(sorted(concerns & FISH)) +
                ". Parvalbumin dapat berperan dalam reaktivitas silang antarikan. "
                "Hubungan spesifik pada anak ini belum dapat ditentukan. "
                "Minta penilaian dokter untuk ikan baru. Pertahankan catatan ikan yang sudah dikonsumsi."
            ),
            "source": FISH_SOURCE,
        }
    if name == "Kacang Tanah":
        return {
            "message": "Jika ada eksim berat atau alergi telur, bicarakan pengenalan kacang tanah dengan dokter. Hindari kacang utuh, potongan kacang dan sesendok selai kental.",
            "source": SOURCES["CDC · kesiapan"],
        }
    return None


def triggers_for_review(history, precautions):
    # Setiap catatan diperiksa terpisah tanpa menebak hubungan berdasarkan nama.
    triggers = {
        key: {"food_id": key, "food_name": row["food_name"], "needs_guidance": False}
        for key, row in history.items() if row["status"] == "perlu_ditinjau"
    }
    for key, row in precautions.items():
        triggers[key] = {
            "food_id": key, "food_name": row["food_name"],
            "needs_guidance": row["kind"] == "doctor_avoid_all_forms",
        }
    return triggers


def assess_serving(context, history, precautions, food, request):
    """Selalu evaluasi ulang data server saat pengasuh mengirim formulir."""
    steps = []

    def result(status, message, **extra):
        return {
            "checks": steps,
            "baby_id": request.baby_id, "food_id": food.food_id, "food_name": food.name,
            "recommendation_eligibility": status, "eligible_for_consideration": status == "PASS",
            "medical_safety_confirmed": False, "message": message,
            "sources": {**SOURCES, "WHO · MPASI": context["age_assessment"]["source"]["url"]},
            **extra,
        }

    steps.append("Tanda bahaya dalam riwayat")
    if context.get("safety_assessment"):
        return result("BLOCK", EMERGENCY_ACTION, emergency_alert=True)
    steps.append("Usia dan cakupan MPASI")
    if not context["age_assessment"]["can_continue"]:
        return result("REVIEW", context["message"])

    steps.append("Pembatasan setiap bahan")
    ids = set(request.ingredient_ids or []) | {food.food_id}
    for decision in ("BLOCK", "REVIEW"):
        for key in sorted(ids & precautions.keys()):
            rule = precautions[key]
            if rule["decision"] == decision:
                return result(decision, f'{rule["food_name"]}. {rule["message"]}')
    steps.append("Riwayat paparan dan respons")
    for key in sorted(ids & history.keys()):
        row = history[key]
        if row["status"] != "tercatat_tanpa_reaksi":
            return result("REVIEW", f'{row["food_name"]} memiliki riwayat yang perlu ditinjau. Jangan coba ulang tanpa arahan dokter.')
    if food.food_id in history or request.first_exposure is not True:
        return result("REVIEW", "Pemeriksaan hanya untuk bahan baru. Periksa riwayat dan pastikan belum pernah diberikan.")
    steps.append("Komposisi dan identitas bahan")
    if request.ingredient_ids != [food.food_id] or food.ingredients or food.name not in food_search_engine.foods:
        return result("REVIEW", "Komposisi belum jelas atau berupa campuran. Pemeriksaan hanya mencakup satu bahan katalog tanpa tambahan.")
    if food.name == "Ikan Tuna":
        return result("REVIEW", "Jenis tuna belum diketahui. Tuna mata besar (bigeye) perlu dihindari karena merkuri. Pastikan jenisnya bersama tenaga kesehatan.", source=MERCURY_SOURCE)
    steps.append("Kesiapan perkembangan")
    if request.ready is not True:
        return result("REVIEW", "Kesiapan perkembangan belum dipastikan. Tunda pemberian dan konsultasikan bila ragu.")
    steps.append("Dugaan pemicu dan risiko alergi")
    triggers = triggers_for_review(history, precautions)
    checks = {check.trigger_id: check.assessment for check in request.trigger_checks}
    if len(checks) != len(request.trigger_checks) or checks.keys() != triggers.keys():
        return result("REVIEW", "Periksa setiap pemicu di profil. Muat ulang daftar jika catatan berubah.")
    for key, trigger in triggers.items():
        if checks[key] == "uncertain" or (trigger["needs_guidance"] and checks[key] != "clinician_guidance"):
            return result("REVIEW", f'Konsultasikan sajian ini dengan dokter terkait catatan {trigger["food_name"]}.')
    if request.allergy_clear is not True:
        return result("REVIEW", "Risiko alergi atau kontak dengan pemicu belum jelas. Konsultasikan bahan ini dengan dokter.")
    for key, label, action in (
        ("texture", "Tekstur", "Sesuaikan tekstur dengan kemampuan menelan anak."),
        ("choking", "Risiko tersedak", "Hilangkan bagian keras, bulat, lengket, biji, tulang dan duri."),
        ("prepared", "Pengolahan", "Periksa pengolahan dan pastikan pangan yang perlu dimasak matang sempurna."),
        ("hygiene", "Kebersihan", "Cuci tangan, bahan dan peralatan dengan air bersih."),
        ("supervised", "Pengawasan", "Pastikan anak duduk tegak dan diawasi sepanjang makan."),
    ):
        steps.append(label)
        if getattr(request, key) is not True:
            return result("MODIFY" if getattr(request, key) is False else "REVIEW", action)
    return result("PASS", "Layak dipertimbangkan untuk dicoba", reason=(
        "Usia termasuk cakupan MPASI, bahan belum tercatat dan tidak ada pembatasan langsung yang tercatat. "
        "Kesiapan, risiko alergi, tekstur, risiko tersedak, pengolahan, kebersihan dan pengawasan "
        "dikonfirmasi pengasuh untuk sajian ini. Hasil ini tidak menjamin bebas reaksi."
    ))
