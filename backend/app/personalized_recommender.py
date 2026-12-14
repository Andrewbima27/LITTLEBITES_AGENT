
import math

from app.models import FoodItem
from app.search_engine import food_search_engine
from app.data_loader import get_food_composition
from app.safety_validator import (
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

def get_baby_food_history(db, baby_id):
    """
    Mengambil riwayat dari Safety Validator.

    Menggunakan satu sumber klasifikasi agar
    tidak terjadi perbedaan status riwayat.
    """

    records = get_safety_food_history(
        db=db,
        baby_id=baby_id,
    )

    if records is None:
        return {}

    history = {}

    for item in records:

        food_id = item["food_id"]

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

def recommend_personalized(
    db,
    baby_id,
    query="",
    top_n=5,
):
    """
    Sistem rekomendasi LITTLEBITES.

    Metode:
    1. TF-IDF untuk pencarian pangan.
    2. Cosine Similarity untuk kemiripan komposisi gizi.
    3. Riwayat tanpa reaksi sebagai referensi pemeringkatan.
    4. Riwayat yang perlu ditinjau sebagai informasi pembanding.
    5. Safety Validator untuk pemeriksaan riwayat langsung.

    Cosine Similarity tidak menentukan alergi.
    """

    query = str(query or "").strip()

    history = get_baby_food_history(
        db=db,
        baby_id=baby_id,
    ) or {}

    foods = db.query(FoodItem).all()

    if not foods:
        return []

    # ======================================
    # A. MEMBUAT VEKTOR SELURUH PANGAN
    # ======================================

    nutrition_vectors = {
        food.name: get_nutrition_vector(food.name)
        for food in foods
    }

    food_by_id = {
        food.food_id: food
        for food in foods
    }

    # ======================================
    # B. REFERENSI TANPA REAKSI
    # ======================================

    tolerated_foods = [
        food_by_id[item["food_id"]]
        for item in history.values()
        if (
            item["status"] == "tercatat_tanpa_reaksi"
            and item["food_id"] in food_by_id
        )
    ]

    has_usable_tolerated_reference = any(
        len(nutrition_vectors.get(food.name, {})) >= 3
        for food in tolerated_foods
    )

    if not query and not has_usable_tolerated_reference:
        return []

    # ======================================
    # C. REFERENSI PERLU DITINJAU
    # ======================================

    concerning_foods = [
        food_by_id[item["food_id"]]
        for item in history.values()
        if (
            item["status"] in {
                "perlu_ditinjau",
                "tanda_bahaya_darurat",
            }
            and item["food_id"] in food_by_id
        )
    ]

    # ======================================
    # D. PENCARIAN TF-IDF
    # ======================================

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
    # REFERENSI PANGAN YANG DICARI
    # ======================================

    query_reference_food = next(
        (
            food for food in foods
            if food.name.casefold() == query.casefold()
        ),
        None,
    )

    query_reference_is_tolerated = False

    if query_reference_food:

        reference_history = history.get(
            query_reference_food.food_id
        )

        query_reference_is_tolerated = (
            reference_history is not None
            and reference_history["status"]
            == "tercatat_tanpa_reaksi"
        )

    recommendations = []

    # ======================================
    # E. PEMROSESAN KANDIDAT
    # ======================================

    for food in foods:

        food_key = food.name.casefold()

        history_item = history.get(food.food_id)

        # Makanan yang sudah tercatat tetap dikeluarkan
        # dari kandidat rekomendasi baru.
        #
        # Namun, makanan tersebut dapat ditampilkan
        # sebagai informasi riwayat jika dicari langsung.

        # Pangan yang sudah memiliki riwayat
        # tidak dimasukkan sebagai kandidat baru.
        if history_item is not None:
            continue


        query_score = float(
            search_results.get(food_key, 0.0)
        )

        # Jika pengguna melakukan pencarian,
        # hanya tampilkan hasil yang ditemukan TF-IDF.

        candidate_vector = nutrition_vectors.get(
            food.name,
            {},
        )

        # ==================================
        # F. KEMIRIPAN DENGAN REFERENSI POSITIF
        # ==================================

        composition_score = 0.0
        positive_matches = []

        for tolerated_food in tolerated_foods:

            reference_vector = nutrition_vectors.get(
                tolerated_food.name,
                {},
            )

            similarity = nutrition_similarity(
                candidate_vector,
                reference_vector,
                nutrition_vectors,
            )

            if similarity > 0:

                positive_matches.append({
                    "food_name": tolerated_food.name,
                    "similarity": similarity,
                })

            composition_score = max(
                composition_score,
                similarity,
            )

        # ==================================
        # G. KEMIRIPAN DENGAN REFERENSI NEGATIF
        # ==================================

        reaction_similarity = 0.0
        concerning_matches = []

        for concerning_food in concerning_foods:

            reference_vector = nutrition_vectors.get(
                concerning_food.name,
                {},
            )

            similarity = nutrition_similarity(
                candidate_vector,
                reference_vector,
                nutrition_vectors,
            )

            if similarity > 0:

                concerning_matches.append({
                    "food_name": concerning_food.name,
                    "similarity": similarity,
                })

            reaction_similarity = max(
                reaction_similarity,
                similarity,
            )

        # ======================================
        # FILTER KANDIDAT TANPA REFERENSI POSITIF
        # ======================================

        # Pada rekomendasi otomatis, kandidat wajib
        # memiliki kemiripan dengan referensi positif.
        # Kemiripan bukan bukti keamanan pangan.

        if not query and composition_score <= 0:
            continue

        # ======================================
        # FILTER BERDASARKAN REFERENSI PENCARIAN
        # ======================================

        # Jika pangan yang dicari sudah tercatat
        # tanpa reaksi, kandidat wajib memiliki
        # kemiripan komposisi gizi yang dapat dihitung.

        if query_reference_is_tolerated:

            if composition_score <= 0:
                continue

        # Jika tidak menggunakan referensi positif,
        # pencarian mengikuti hasil TF-IDF.

        elif query and query_score <= 0:

            continue

        concerning_matches.sort(
            key=lambda item: item["similarity"],
            reverse=True,
        )

        positive_matches.sort(
            key=lambda item: item["similarity"],
            reverse=True,
        )

        # ==================================
        # H. PENANDA KEMIRIPAN KOMPOSISI
        # ==================================

        similarity_warning = (
            reaction_similarity >= SIMILARITY_DISPLAY_THRESHOLD
        )

        similarity_warning_references = [
            item["food_name"]
            for item in concerning_matches
            if (
                item["similarity"]
                >= SIMILARITY_DISPLAY_THRESHOLD
            )
        ]


        # ==================================
        # I. SKOR PEMERINGKATAN
        # ==================================

        # TF-IDF menjadi prioritas utama ketika
        # pengguna memasukkan kata kunci pencarian.
        #
        # Cosine Similarity digunakan sebagai
        # pembeda tambahan ketika skor pencarian sama.
        #
        # Jika tidak ada query, gunakan kemiripan
        # dengan pangan yang tercatat tanpa reaksi.
        #
        # Kedua skor tidak digabungkan menggunakan
        # bobot arbitrer.

        if query:

            final_score = query_score

            if composition_score > 0:

                personalization_status = (
                    "pencarian_dan_kemiripan_komposisi"
                )

            else:

                personalization_status = (
                    "pencarian_tfidf"
                )

        elif composition_score > 0:

            final_score = composition_score

            personalization_status = (
                "kemiripan_dengan_pangan_tanpa_reaksi"
            )

        else:

            final_score = 0.0

            personalization_status = (
                "belum_ada_referensi_positif"
            )


        # ==================================
        # J. KEPUTUSAN BERDASARKAN RIWAYAT
        # ==================================

        safety_status = "belum_ada_riwayat"

        safety_message = (
            "Belum terdapat catatan respons langsung "
            "untuk kandidat pangan ini. Status tersebut "
            "bukan jaminan keamanan pangan."
        )

        # Kandidat baru tetap dapat dipertimbangkan.
        # Kemiripan komposisi tidak mengubah status ini.
        eligible = True

        recommendation_decision = (
            "kandidat_untuk_dipertimbangkan"
        )

        # ==================================
        # K. MENYIMPAN HASIL
        # ==================================

        recommendations.append({

            "food_id": food.food_id,

            "food_name": food.name,

            "category": getattr(
                food,
                "food_group",
                "Kategori belum tersedia",
            ),

            # Skor pencarian TF-IDF.
            "query_similarity": round(
                query_score,
                6,
            ),

            # Kemiripan dengan makanan tanpa reaksi.
            "composition_similarity": round(
                composition_score,
                6,
            ),

            "history_similarity": round(
                composition_score,
                6,
            ),

            # Kemiripan dengan makanan yang perlu ditinjau.
            "reaction_similarity": round(
                reaction_similarity,
                6,
            ),

            # Skor untuk pengurutan kandidat.
            "similarity_score": round(
                float(final_score),
                6,
            ),

            "ranking_score": round(
                float(final_score),
                6,
            ),

            "personalization_status": (
                personalization_status
            ),

            "history_reference": [
                item.name
                for item in tolerated_foods
            ],

            "positive_similarity_details": (
                positive_matches
            ),

            "concerning_reference": [
                item.name
                for item in concerning_foods
            ],

            "concerning_similarity_details": (
                concerning_matches
            ),

            # Hanya informasi kemiripan.
            "similarity_warning": similarity_warning,

            "similarity_warning_references": (
                similarity_warning_references
            ),

            # Keputusan berdasarkan riwayat langsung.
            "eligible_for_recommendation": eligible,

            "recommendation_decision": (
                recommendation_decision
            ),

            "safety_status": safety_status,

            "safety_message": safety_message,

            "similarity_note": (
                "Kemiripan komposisi gizi hanya menunjukkan "
                "kesamaan nilai parameter gizi dalam dataset. "
                "Nilai tersebut tidak mengidentifikasi protein "
                "alergen, tidak membuktikan alergi silang, "
                "dan bukan diagnosis medis."
            ),

            "safety_note": (
                "Status pangan didasarkan pada riwayat "
                "pengamatan pengasuh. Kandidat yang belum "
                "memiliki riwayat tidak otomatis dinyatakan aman."
            ),
        })

    # ======================================
    # L. PENGURUTAN KANDIDAT
    # ======================================

    recommendations.sort(
        key=lambda item: (
            0 if (
                query
                and item["food_name"].casefold() == query.casefold()
                and item.get("personalization_status") == "sudah_tercatat"
            ) else 1,

            -item["ranking_score"],
            -item["composition_similarity"],
            item["food_name"].casefold(),
        )
    )

    return recommendations[
        :max(1, min(top_n, MAX_CANDIDATES))
    ]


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
        food.name: get_nutrition_vector(food.name)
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
