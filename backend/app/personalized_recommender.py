
import math

from app.models import FoodItem
from app.allergen_references import protein_reference
from app.rule_engine import food_education
from app.serving_safety import serving_note
from app.search_engine import CATEGORY_MAPPING, food_search_engine
from app.data_loader import get_food_composition
from app.safety_validator import (
    HistoryUnavailable,
    load_precautions,
    get_baby_food_history as get_safety_food_history,
)


# ==========================================
# KONFIGURASI REKOMENDASI
# ==========================================

NUTRITION_PARAMETERS = [
    "Kadar Air",
    "Kadar Abu",
    "Kadar Protein",
    "Kadar Lemak",
    "Karbohidrat Total",
]

# Hanya untuk pengelompokan informasi kemiripan.
# Bukan ambang alergi atau keamanan pangan.
SIMILARITY_DISPLAY_THRESHOLD = 0.90

MAX_CANDIDATES = 22


# ==========================================
# 1. RIWAYAT PANGAN BAYI
# ==========================================

def get_baby_food_history(db, baby_id) -> dict[int, dict]:
    """
    Mengambil riwayat dari Safety Validator.

    Menggunakan satu sumber klasifikasi agar
    tidak terjadi perbedaan status riwayat.
    """

    records = get_safety_food_history(
        db=db,
        baby_id=baby_id,
    )

    return index_history(records)


def index_history(records) -> dict[int, dict]:
    if not isinstance(records, list):
        raise HistoryUnavailable()

    history = {}

    for item in records:

        if not isinstance(item, dict) or not {"food_id", "food_name", "history_status"} <= item.keys():
            raise HistoryUnavailable()
        food_id = item["food_id"]
        if food_id in history or not item["food_name"] or not item["history_status"]:
            raise HistoryUnavailable()

        history[food_id] = {
            "food_id": food_id,
            "food_name": item["food_name"],
            "status": item["history_status"],
            "ingredients": item.get("ingredients", ""),
        }

    return history


# ==========================================
# 2. MENGAMBIL KOMPOSISI GIZI
# ==========================================

def get_nutrition_vector(food_name):
    """
    Mengambil lima parameter gizi dari dataset.

    Parameter:
    - Kadar Air
    - Kadar Abu
    - Kadar Protein
    - Kadar Lemak
    - Karbohidrat Total
    """

    rows = get_food_composition(food_name)

    if not rows:
        return {}

    vector = {}

    for row in rows:

        parameter = row.get("parameter")
        value = row.get("value_numeric")

        if (
            parameter in NUTRITION_PARAMETERS
            and value is not None
        ):

            try:
                vector[parameter] = float(value)

            except (TypeError, ValueError):
                continue

    return vector


# ==========================================
# 3. COSINE SIMILARITY KOMPOSISI GIZI
# ==========================================

def nutrition_similarity(
    vector_a,
    vector_b,
    nutrition_vectors=None,
):
    """
    Menghitung Cosine Similarity berdasarkan
    komposisi gizi dua bahan pangan.

    Normalisasi menggunakan nilai maksimum
    setiap parameter dalam dataset.

    Skor bukan probabilitas alergi.
    """

    common_parameters = [
        parameter
        for parameter in NUTRITION_PARAMETERS
        if (
            parameter in vector_a
            and parameter in vector_b
        )
    ]

    # Minimal tiga parameter harus tersedia.
    if len(common_parameters) < 3:
        return 0.0

    values_a = []
    values_b = []

    for parameter in common_parameters:

        if nutrition_vectors:

            parameter_values = [
                vector[parameter]
                for vector in nutrition_vectors.values()
                if parameter in vector
            ]

            scale = max(
                [
                    abs(float(value))
                    for value in parameter_values
                ],
                default=0.0,
            )

        else:

            scale = max(
                abs(float(vector_a[parameter])),
                abs(float(vector_b[parameter])),
            )

        if scale == 0:

            values_a.append(0.0)
            values_b.append(0.0)

        else:

            values_a.append(
                float(vector_a[parameter]) / scale
            )

            values_b.append(
                float(vector_b[parameter]) / scale
            )

    dot_product = sum(
        a * b
        for a, b in zip(values_a, values_b)
    )

    magnitude_a = math.sqrt(
        sum(value ** 2 for value in values_a)
    )

    magnitude_b = math.sqrt(
        sum(value ** 2 for value in values_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    similarity = dot_product / (
        magnitude_a * magnitude_b
    )

    return round(
        max(0.0, min(1.0, similarity)),
        6,
    )


# ==========================================
# 4. REKOMENDASI PERSONAL LITTLEBITES
# ==========================================

def nutrition_references(food, history, precautions):
    """Konteks gizi hanya untuk sajian yang sudah lolos pemeriksaan."""
    references = [
        row["food_name"] for key, row in history.items()
        if row["status"] == "tercatat_tanpa_reaksi" and key not in precautions
        and row["food_name"] in food_search_engine.foods and not row.get("ingredients")
    ]
    if not references:
        return []
    vectors = {name: get_nutrition_vector(name) for name in food_search_engine.foods}
    matches = []
    for name in references:
        score = nutrition_similarity(vectors[food.name], vectors[name], vectors)
        if score > 0:
            matches.append({"food_name": name, "similarity": score})
    return sorted(matches, key=lambda item: -item["similarity"])


def recommend_personalized(
    db,
    baby_id,
    query="",
    top_n=5,
    *,
    history=None,
    browse_month=None,
    precautions=None,
):
    """Daftar eksplorasi belum dinilai. Urutan hanya menurut pencarian atau variasi bulanan."""
    query = str(query or "").strip()

    if history is None:
        history = get_baby_food_history(db, baby_id)
    if not isinstance(history, dict):
        raise HistoryUnavailable()
    if any(item["status"] == "tanda_bahaya_darurat" for item in history.values()):
        return []

    # Hanya komoditas yang dapat dihubungkan ke dataset dan jurnal SQL.
    names = {name.casefold(): name for name in food_search_engine.foods}
    foods = [
        food for food in db.query(FoodItem).all()
        if food.name.strip().casefold() in names
    ]
    keys = {food.name.strip().casefold() for food in foods}
    if not foods or len(keys) != len(foods):
        raise CatalogUnavailable()
    if precautions is None:
        precautions = load_precautions(db, baby_id)
    # Keluarkan bahan yang dibatasi sebelum pemilihan referensi maupun pemeringkatan.
    foods = [food for food in foods if food.food_id not in precautions]
    recorded_names = {item["food_name"].strip().casefold() for item in history.values()}
    browsing = browse_month is not None and not query

    search_results = {}

    if query:

        results = food_search_engine.search(
            query,
            top_n=MAX_CANDIDATES,
        )

        search_results = {
            result["food_name"].casefold():
            float(result["similarity_score"])
            for result in results
        }

    # ======================================
    recommendations = []

    # ======================================
    # E. PEMROSESAN KANDIDAT
    # ======================================

    for food in foods:

        food_key = food.name.strip().casefold()

        if food.food_id in history or food_key in recorded_names:
            continue
        query_score = float(search_results.get(food_key, 0.0))
        if query and query_score <= 0:
            continue

        if browsing:
            mode, reason = "contoh_bulanan", "Contoh bergilir dari kelompok pangan ini."
        elif query:
            mode, reason = "pencarian_tfidf", "Nama atau kelompok sesuai pencarian."
        else:
            mode, reason = "katalog", "Belum ada catatan pemberian bahan ini."

        recommendations.append({
            "food_id": food.food_id,
            "food_name": food.name,
            "education": food_education(names[food_key]),
            "protein_reference": protein_reference(names[food_key], food.ingredients),
            "serving_note": serving_note(names[food_key], history, precautions),
            "category": CATEGORY_MAPPING.get(names[food_key], food.food_group or "Lainnya"),
            "query_similarity": query_score,
            "composition_similarity": None,
            "history_similarity": None,
            "similarity_score": query_score,
            "ranking_score": query_score,
            "personalization_status": mode,
            "history_reference": [],
            "positive_similarity_details": [],
            "safety_status": "belum_ada_riwayat",
            "safety_message": (
                "Belum ada catatan paparan langsung. Kesiapan, tekstur, risiko tersedak, "
                "pengolahan, kebersihan dan alergen belum dapat dipastikan."
            ),
            "recommendation_eligibility": "REVIEW",
            "eligible_for_recommendation": False,
            "eligible_for_consideration": False,
            "recommendation_decision": "perlu_pemeriksaan_lanjutan",
            "reason": reason,
        })

    recommendations.sort(key=lambda item: (
        -item["ranking_score"], item["food_name"].casefold()
    ))
    if browsing:
        recommendations = monthly_examples(recommendations, browse_month)
    return recommendations[:max(1, min(top_n, MAX_CANDIDATES))]


class CatalogUnavailable(Exception):
    """Katalog kosong atau identitas pangan ganda."""


def monthly_examples(items, age_months):
    """Variasi tampilan saja. Tidak menetapkan usia minimum suatu bahan."""
    groups = {}
    for item in items:
        group = item["category"]
        if group.startswith("pangan hewani"):
            group = "pangan hewani"
        groups.setdefault(group, []).append(item)
    # Beri setiap kelompok satu tempat. Urutan dalam kelompok mengikuti ranking.
    offset = max(0, age_months - 6)
    return [group[offset % len(group)] for group in groups.values()]


# ==========================================
# 5. MEMBANDINGKAN DUA PANGAN
# ==========================================

def compare_food_similarity(
    db,
    food_name_a,
    food_name_b,
):
    """
    Membandingkan komposisi gizi dua bahan pangan.
    """

    foods = db.query(FoodItem).all()

    food_a = next(
        (
            food for food in foods
            if food.name.casefold()
            == food_name_a.casefold()
        ),
        None,
    )

    food_b = next(
        (
            food for food in foods
            if food.name.casefold()
            == food_name_b.casefold()
        ),
        None,
    )

    if not food_a or not food_b:

        return {
            "success": False,
            "message": (
                "Salah satu makanan tidak ditemukan."
            ),
        }

    nutrition_vectors = {
        food.name: get_nutrition_vector(food.name.strip())
        for food in foods
    }

    vector_a = nutrition_vectors.get(
        food_a.name,
        {},
    )

    vector_b = nutrition_vectors.get(
        food_b.name,
        {},
    )

    common_parameters = [
        parameter
        for parameter in NUTRITION_PARAMETERS
        if (
            parameter in vector_a
            and parameter in vector_b
        )
    ]

    score = nutrition_similarity(
        vector_a,
        vector_b,
        nutrition_vectors,
    )

    return {

        "success": True,

        "food_a": food_a.name,

        "food_b": food_b.name,

        "common_parameters": common_parameters,

        "common_parameters_count": len(
            common_parameters
        ),

        "nutrition_vector_a": vector_a,

        "nutrition_vector_b": vector_b,

        "cosine_similarity": score,

        "display_threshold": SIMILARITY_DISPLAY_THRESHOLD,

        "high_composition_similarity": (
            score >= SIMILARITY_DISPLAY_THRESHOLD
        ),

        "interpretation": (
            "Skor menunjukkan kemiripan komposisi gizi, "
            "bukan probabilitas alergi atau keamanan pangan."
        ),
    }
