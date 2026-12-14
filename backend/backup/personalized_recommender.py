from app.models import FoodItem, FoodIntroduction, FoodResponse
from app.search_engine import food_search_engine
from app.data_loader import get_food_composition
from app.safety_validator import classify_food_response
import re


def normalize_ingredient(value):
    """Menyamakan format nama bahan."""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def parse_ingredients(value):
    """
    Membaca bahan dari list atau string.
    Contoh string: 'ayam, beras, wortel'
    """
    if not value:
        return set()

    if isinstance(value, list):
        ingredients = value
    else:
        ingredients = re.split(r"[,;]", str(value))

    return {
        normalize_ingredient(item)
        for item in ingredients
        if item and normalize_ingredient(item)
    }


def composition_similarity(ingredients_a, ingredients_b):
    """
    Menghitung Jaccard Similarity antara dua kumpulan bahan.
    """
    set_a = parse_ingredients(ingredients_a)
    set_b = parse_ingredients(ingredients_b)

    if not set_a or not set_b:
        return 0.0

    intersection = set_a.intersection(set_b)
    union = set_a.union(set_b)

    return len(intersection) / len(union)

NUTRITION_PARAMETERS = [
    "Kadar Air",
    "Kadar Abu",
    "Kadar Protein",
    "Kadar Lemak",
    "Karbohidrat Total",
]

# Ambang awal untuk pengujian prototipe.
# Belum merupakan ambang klinis alergi.
SIMILARITY_THRESHOLD = 0.90


def get_nutrition_vector(food_name):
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
                pass

    return vector




import math


def nutrition_similarity(vector_a, vector_b, nutrition_vectors=None):
    """
    Menghitung Cosine Similarity komposisi gizi.
    Nilai setiap parameter dinormalisasi berdasarkan
    nilai maksimum parameter tersebut dalam dataset.
    """

    common_parameters = [
        parameter
        for parameter in NUTRITION_PARAMETERS
        if parameter in vector_a
        and parameter in vector_b
        and vector_a[parameter] is not None
        and vector_b[parameter] is not None
    ]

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
                and vector[parameter] is not None
            ]

            scale = max(
                [abs(float(value)) for value in parameter_values],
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
        sum(a ** 2 for a in values_a)
    )

    magnitude_b = math.sqrt(
        sum(b ** 2 for b in values_b)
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


# Respons yang secara eksplisit menunjukkan tidak ada reaksi.
NO_REACTION_PHRASES = {
    "tidak ada reaksi",
    "tidak ada respons",
    "tidak ada gejala",
    "normal",
    "baik",
    "no reaction",
    "no symptoms",
}

NO_SYMPTOM_VALUES = {
    "",
    "none",
    "null",
    "tidak ada",
    "tidak diketahui",
    "n/a",
    "na",
}

# Respons yang belum cukup jelas untuk dianggap tanpa reaksi.
UNCLEAR_PHRASES = {
    "belum diketahui",
    "belum diamati",
    "belum ada catatan",
    "belum dicatat",
}


def normalize_text(value):
    """Normalisasi teks untuk pencocokan respons."""
    if not value:
        return ""

    return " ".join(str(value).lower().strip().split())


def is_no_reaction(response):
    """
    Memeriksa apakah respons secara eksplisit
    menyatakan tidak ada reaksi.
    Bisa menerima objek FoodResponse atau string.
    """

    if hasattr(response, "observed_response"):
        observed = normalize_text(
            response.observed_response
        )
    else:
        observed = normalize_text(response)

    return observed in NO_REACTION_PHRASES


def has_concerning_response(response):
    observed = normalize_text(
        response.observed_response or ""
    )

    symptom = normalize_text(
        response.symptom_category or ""
    )

    severity = normalize_text(
        response.severity or ""
    )

    # Jika respons secara eksplisit menyatakan
    # tidak ada reaksi, periksa gejala dan severity.
    if is_no_reaction(observed):
        symptom_present = (
            symptom not in NO_SYMPTOM_VALUES
        )

        severity_present = (
            severity not in NO_SYMPTOM_VALUES
        )

        return symptom_present or severity_present

    concerning_words = {
        "gatal",
        "ruam",
        "bengkak",
        "muntah",
        "diare",
        "sesak",
        "batuk",
        "kemerahan",
        "alergi",
    }

    if (
        symptom not in NO_SYMPTOM_VALUES
        or severity not in NO_SYMPTOM_VALUES
    ):
        return True

    return any(
        word in observed
        for word in concerning_words
    )


def get_baby_food_history(db, baby_id):
    """
    Mengambil riwayat pengenalan makanan bayi.

    Status:
    - perlu_ditinjau
    - tercatat_tanpa_reaksi
    - respons_belum_jelas
    """

    introductions = (
        db.query(FoodIntroduction)
        .filter(FoodIntroduction.baby_id == baby_id)
        .all()
    )

    history = {}

    for introduction in introductions:
        food = (
            db.query(FoodItem)
            .filter(FoodItem.food_id == introduction.food_id)
            .first()
        )

        if not food:
            continue

        food_id = food.food_id

        if food_id not in history:
            history[food_id] = {
                "food_id": food_id,
                "food_name": food.name,
                "status": "respons_belum_jelas",
                "responses": [],
                "response_statuses": [],
            }

        responses = (
            db.query(FoodResponse)
            .filter(
                FoodResponse.introduction_id
                == introduction.introduction_id
            )
            .all()
        )

        history_item = history[food_id]

        for response in responses:
            status = classify_food_response(response)

            history_item["responses"].append(response)
            history_item["response_statuses"].append(status)

    # Menentukan status akhir berdasarkan seluruh respons.
    for item in history.values():
        statuses = item["response_statuses"]

        if "perlu_ditinjau" in statuses:
            item["status"] = "perlu_ditinjau"

        elif (
            statuses
            and all(
                status == "tercatat_tanpa_reaksi"
                for status in statuses
            )
        ):
            item["status"] = "tercatat_tanpa_reaksi"

        else:
            item["status"] = "respons_belum_jelas"



def get_history_similarity(food_name, tolerated_foods):
    """
    Mengukur kemiripan nama/kategori kandidat terhadap
    makanan yang tercatat tanpa reaksi.

    Nilai ini adalah skor kemiripan teks,
    bukan probabilitas keamanan.
    """
    if not tolerated_foods:
        return 0.0

    similarities = []

    for tolerated_food in tolerated_foods:
        results = food_search_engine.search(
            tolerated_food,
            top_n=22,
        )

        for result in results:
            if result["food_name"].casefold() == food_name.casefold():
                similarities.append(
                    result["similarity_score"]
                )
                break

    if not similarities:
        return 0.0

    return max(similarities)



def recommend_personalized(
    db,
    baby_id,
    query="",
    top_n=5,
):
    """
    Rekomendasi LITTLEBITES berdasarkan:
    1. TF-IDF dari query pengguna.
    2. Kemiripan komposisi dengan makanan tanpa reaksi.
    3. Filter kandidat yang mirip dengan makanan
       yang memiliki respons perlu ditinjau.

    Skor adalah skor rekomendasi, bukan probabilitas aman.
    """
    query = normalize_text(query)

    history = get_baby_food_history(db, baby_id)
    foods = db.query(FoodItem).all()

    # Ambil data komposisi gizi dari dataset Bapanas
    nutrition_vectors = {
        food.name: get_nutrition_vector(food.name)
        for food in foods
    }

    food_by_id = {
        food.food_id: food
        for food in foods
    }

    # Referensi positif: makanan yang tercatat tanpa reaksi.
    tolerated_foods = [
        food_by_id[item["food_id"]]
        for item in history.values()
        if (
            item["status"] == "tercatat_tanpa_reaksi"
            and item["food_id"] in food_by_id
        )
    ]

    # Referensi filter: makanan yang perlu ditinjau.
    concerning_foods = [
        food_by_id[item["food_id"]]
        for item in history.values()
        if (
            item["status"] == "perlu_ditinjau"
            and item["food_id"] in food_by_id
        )
    ]

    # Skor TF-IDF berdasarkan pencarian pengguna.
    search_results = {}

    if query:
        results = food_search_engine.search(
            query,
            top_n=22,
        )

        search_results = {
            result["food_name"].casefold():
            result["similarity_score"]
            for result in results
        }

    recommendations = []

    # Ambang awal untuk demonstrasi project.

    for food in foods:
        food_key = food.name.casefold()
        history_item = history.get(food.food_id)

        # Jangan rekomendasikan makanan yang sudah
        # tercatat tanpa reaksi sebagai makanan baru.
        if (
            history_item
            and history_item["status"]
            == "tercatat_tanpa_reaksi"
        ):
            continue

        # Kandidat dengan respons belum jelas atau
        # perlu ditinjau tidak dimasukkan.
        if history_item and history_item["status"] in {
            "perlu_ditinjau",
            "respons_belum_jelas",
        }:
            continue

        candidate_vector = nutrition_vectors.get(
            food.name,
            {}
        )

        # Hitung kemiripan komposisi terhadap makanan
        # yang tercatat tanpa reaksi.
        composition_score = 0.0

        for tolerated_food in tolerated_foods:
            reference_vector = nutrition_vectors.get(
                tolerated_food.name,
                {}
            )

            similarity = nutrition_similarity(
                candidate_vector,
                reference_vector,
                nutrition_vectors,
            )

            composition_score = max(
                composition_score,
                similarity,
            )

        query_score = search_results.get(
            food_key,
            0.0,
        )

        # Menghitung kemiripan kandidat terhadap pangan
        # yang memiliki respons dan perlu ditinjau.
        reaction_similarity = 0.0

        for concerning_food in concerning_foods:
            reference_vector = nutrition_vectors.get(
                concerning_food.name,
                {}
            )

            similarity = nutrition_similarity(
                candidate_vector,
                reference_vector,
                nutrition_vectors,
            )

            reaction_similarity = max(
                reaction_similarity,
                similarity,
            )

        # Kandidat yang memiliki kemiripan tinggi dengan
        # pangan yang perlu ditinjau tidak dimasukkan.
        if reaction_similarity >= SIMILARITY_THRESHOLD:
            continue

        # Jika pengguna memasukkan kata kunci,
        # kandidat harus ditemukan oleh mesin pencarian.
        if query and query_score <= 0:
            continue

        if query and composition_score > 0:
            final_score = (
                0.4 * query_score
                + 0.6 * composition_score
            )

            personalization_status = (
                "dipersonalisasi_berdasarkan_komposisi"
            )

        elif composition_score > 0:
            final_score = composition_score

            personalization_status = (
                "dipersonalisasi_berdasarkan_komposisi"
            )

        elif query:
            final_score = query_score

            personalization_status = (
                "riwayat_digunakan_sebagai_filter"
            )

        else:
            continue

        if final_score <= 0:
            continue

        recommendations.append({
            "food_id": food.food_id,
            "food_name": food.name,
            "category": getattr(
                food,
                "food_group",
                "Kategori belum tersedia",
            ),

            "query_similarity": round(
                float(query_score),
                6,
            ),

            "history_similarity": round(
                float(composition_score),
                6,
            ),

            "composition_similarity": round(
                float(composition_score),
                6,
            ),

            "reaction_similarity": round(
                float(reaction_similarity),
                6,
            ),

            "similarity_score": round(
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

            "safety_status": "belum_ada_riwayat",

            "safety_message": (
                "Belum ada catatan respons untuk "
                "kandidat makanan ini."
            ),

            "eligible_for_recommendation": True,

            "safety_note": (
                "Skor kemiripan digunakan untuk "
                "personalisasi rekomendasi dan bukan "
                "jaminan keamanan makanan."
            ),
        })

    recommendations.sort(
        key=lambda item: item["similarity_score"],
        reverse=True,
    )

    return recommendations[
        :max(1, min(top_n, 22))
    ]


def compare_food_similarity(db, food_name_a, food_name_b):
    """
    Menguji Cosine Similarity dua makanan
    berdasarkan komposisi gizi dalam dataset.
    """

    foods = db.query(FoodItem).all()

    food_a = next(
        (
            food for food in foods
            if food.name.casefold() == food_name_a.casefold()
        ),
        None,
    )

    food_b = next(
        (
            food for food in foods
            if food.name.casefold() == food_name_b.casefold()
        ),
        None,
    )

    if not food_a or not food_b:
        return {
            "success": False,
            "message": "Salah satu makanan tidak ditemukan."
        }

    nutrition_vectors = {
        food.name: get_nutrition_vector(food.name)
        for food in foods
    }

    vector_a = nutrition_vectors.get(food_a.name, {})
    vector_b = nutrition_vectors.get(food_b.name, {})

    common_parameters = [
        parameter
        for parameter in NUTRITION_PARAMETERS
        if parameter in vector_a and parameter in vector_b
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
        "common_parameters_count": len(common_parameters),
        "nutrition_vector_a": vector_a,
        "nutrition_vector_b": vector_b,
        "cosine_similarity": score,
        "threshold": SIMILARITY_THRESHOLD,
        "passes_threshold": score >= SIMILARITY_THRESHOLD,
    }
