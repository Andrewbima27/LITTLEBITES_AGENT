import re

from sqlalchemy.orm import Session

from app.models import (
    BabyProfile,
    FoodItem,
    FoodIntroduction,
    FoodResponse,
)


# ==========================================
# 1. KONFIGURASI KLASIFIKASI
# ==========================================

NO_SYMPTOM_VALUES = {
    "",
    "none",
    "null",
    "tidak ada",
    "tidak diketahui",
    "tidak_diketahui",
    "tidak_dikategorikan",
    "belum_pasti",
    "n/a",
    "na",
    "belum_diisi",
}

NO_REACTION_PHRASES = {
    "tidak ada reaksi",
    "tanpa reaksi",
    "tidak ada reaksi yang diamati",
    "ga ada reaksi",
    "gak ada reaksi",
    "nggak ada reaksi",
    "tidak bereaksi",
    "tidak menunjukkan reaksi",
    "tidak muncul reaksi",
    "tidak ada gejala",
    "tidak muncul gejala",
    "tidak mengalami reaksi",
    "tidak ada keluhan",
    "tidak mengalami keluhan",
    "tidak ada perubahan",
    "tidak ada perubahan yang diamati",
    "tidak ada perubahan atau efek",
    "tidak terlihat perubahan",
    "tidak terlihat gejala",
}

SYMPTOM_KEYWORDS = {
    "gatal",
    "ruam",
    "biduran",
    "urtikaria",
    "kemerahan",
    "bercak merah",
    "kulit merah",
    "bengkak",
    "muntah",
    "mual",
    "diare",
    "mencret",
    "sakit perut",
    "nyeri perut",
    "sembelit",
    "batuk",
    "sesak",
    "mengi",
    "wheezing",
    "bersin",
    "mata gatal",
    "mata berair",
    "eksim memburuk",
}

EMERGENCY_KEYWORDS = {
    "sesak",
    "sulit bernapas",
    "susah bernapas",
    "sulit bernafas",
    "susah bernafas",
    "napas sulit",
    "wheezing",
    "mengi",
    "bibir membiru",
    "wajah membiru",
    "lidah bengkak",
    "tenggorokan bengkak",
    "pingsan",
    "tidak sadar",
    "kejang",
    "sesak napas",
    "tidak bisa bernapas",
    "tidak bisa bernafas",
    "napas terhenti",
    "tersedak",
    "sesak nafas",
    "nafas sulit",
    "sulit menelan",
    "bengkak tenggorokan",
    "bengkak lidah",
    "tidak merespons",
    "tidak merespon",
    "kulit membiru",
    "lidah membiru",
    "lemas lunglai",
    "tidak responsif",
}

EMERGENCY_CATEGORIES = {
    "tanda_bahaya",
    "anafilaksis",
    "gangguan_pernapasan",
    "pembengkakan_lidah",
    "pembengkakan_tenggorokan",
    "penurunan_kesadaran",
}

SEVERE_VALUES = {
    "berat",
    "parah",
    "severe",
}

NEGATION_PATTERN = re.compile(
    r"\b(?:tidak|tak|ga|gak|nggak|enggak|belum|bukan|tanpa)\b"
    r"(?:\s+(?:ada|muncul|mengalami|terlihat|menunjukkan|timbul|disertai|gejala|merasa))*\s*$"
)


# ==========================================
# 2. NORMALISASI TEKS
# ==========================================

def normalize_text(value):

    if value is None:
        return ""

    return " ".join(
        str(value).lower().strip().split()
    )

NEGATION_CUES = {
    "tidak ada",
    "tidak muncul",
    "tidak mengalami",
    "tidak terlihat",
    "tidak menunjukkan",
    "tidak timbul",
    "belum ada",
    "tidak disertai",
    "tanpa",
    "ga ada",
    "gak ada",
    "nggak ada",
    "enggak ada",
}

UNCERTAINTY_PHRASES = {
    "belum yakin",
    "belum tahu",
    "tidak tahu",
    "tidak pasti",
    "ragu",
    "tidak yakin",
    "belum dapat dipastikan",
    "belum jelas",
    "belum diketahui",
}


def has_unnegated_keyword(text, keywords):

    text = normalize_text(text)

    clauses = re.split(
        r"[,;.!?]|\b(?:tetapi|namun|tapi|melainkan)\b",
        text
    )

    for clause in clauses:

        for keyword in keywords:

            start = 0

            while True:

                index = clause.find(keyword, start)

                if index == -1:
                    break

                prefix = clause[:index]

                is_negated = any(
                    cue in prefix
                    for cue in NEGATION_CUES
                )

                if not is_negated:
                    return True

                start = index + len(keyword)

    return False


def has_positive_keyword(text, keywords):

    contrast_words = {
        "tapi",
        "tetapi",
        "namun",
        "sedangkan",
        "malah",
        "justru",
    }

    for keyword in keywords:

        for match in re.finditer(
            re.escape(keyword),
            text
        ):

            prefix = text[
                max(0, match.start() - 45):
                match.start()
            ]

            negation = NEGATION_PATTERN.search(prefix)

            if negation:

                negated_tail = prefix[
                    negation.start():
                ]

                has_contrast = any(
                    word in negated_tail.split()
                    for word in contrast_words
                )

                has_sentence_break = bool(
                    re.search(r"[.!?;]\s*$", prefix)
                )

                if not has_contrast and not has_sentence_break:
                    continue

            return True

    return False

# ==========================================
# 3. KLASIFIKASI RESPONS PANGAN
# ==========================================

def classify_food_response_detail(response):
    """
    Mengklasifikasikan respons berdasarkan
    catatan pengasuh dan data terstruktur.

    Bukan diagnosis alergi.
    """

    observed = normalize_text(
        response.observed_response
    )

    caregiver_notes = normalize_text(
        response.caregiver_notes
    )

    symptom = normalize_text(
        response.symptom_category
    )

    severity = normalize_text(
        response.severity
    )

    # Negasi hanya berlaku di dalam satu kolom dan satu klausa.
    clauses = [
        part.strip()
        for field in (observed, caregiver_notes)
        for part in re.split(r"[,;.!?]|\b(?:tapi|tetapi|namun|lalu|kemudian)\b", field)
        if part.strip()
    ]

    review_status = normalize_text(
        response.review_status
    )


    # --------------------------------------
    # A. DETEKSI TANDA BAHAYA DARURAT
    # --------------------------------------

    emergency_category = (
        symptom in EMERGENCY_CATEGORIES
    )

    emergency_text = any(
        has_positive_keyword(part, EMERGENCY_KEYWORDS) for part in clauses
    )

    severe_response = (
        severity in SEVERE_VALUES
    )

    if (
        emergency_category
        or emergency_text
        or severe_response
    ):

        return {
            "status": "tanda_bahaya_darurat",
            "urgency": "darurat",
            "reason": (
                "Terdapat catatan tanda bahaya atau "
                "tingkat keparahan berat. Diperlukan "
                "pertolongan medis segera."
            ),
        }

    # --------------------------------------
    # B. STATUS PENINJAUAN MANUAL
    # --------------------------------------

    # Status peninjauan manual diperiksa setelah
    # tanda bahaya darurat.

    if review_status in {
        "perlu_ditinjau",
        "perlu_tindak_lanjut",
    }:

        return {
            "status": "perlu_ditinjau",
            "urgency": "tinjau",
            "reason": (
                "Catatan telah ditandai untuk "
                "memerlukan peninjauan."
            ),
        }

    # --------------------------------------
    # C. DETEKSI GEJALA
    # --------------------------------------

    structured_symptom = (
        symptom not in NO_SYMPTOM_VALUES
    )

    symptom_text = any(
        has_positive_keyword(part, SYMPTOM_KEYWORDS) for part in clauses
    )

    reported_severity = (
        severity in {"ringan", "sedang", "moderate", "mild"}
    )

    if (
        structured_symptom
        or symptom_text
        or reported_severity
        or any(phrase in part for part in clauses for phrase in UNCERTAINTY_PHRASES)
    ):

        return {
            "status": "perlu_ditinjau",
            "urgency": "tinjau",
            "reason": (
                "Terdapat catatan gejala atau respons "
                "yang memerlukan penilaian lebih lanjut."
            ),
        }

    # --------------------------------------
    # D. TIDAK ADA REAKSI YANG DILAPORKAN
    # --------------------------------------

    explicit_no_reaction = any(
        re.search(r"\b" + re.escape(phrase) + r"\b", part)
        for part in clauses for phrase in NO_REACTION_PHRASES
    )

    # "Tidak ada ruam" saja belum menjelaskan respons secara keseluruhan.
    if explicit_no_reaction and symptom != "belum_pasti":
        return {
            "status": "tercatat_tanpa_reaksi",
            "urgency": "normal",
            "reason": (
                "Pengasuh secara eksplisit mencatat "
                "tidak ada reaksi yang diamati."
            ),
        }

    # --------------------------------------
    # E. RESPONS BELUM JELAS
    # --------------------------------------

    return {
        "status": "respons_belum_jelas",
        "urgency": "tidak_diketahui",
        "reason": (
            "Informasi respons belum cukup jelas "
            "untuk menentukan klasifikasi."
        ),
    }


def classify_food_response(response: FoodResponse) -> str:

    return classify_food_response_detail(
        response
    )["status"]


# ==========================================
# 4. AGREGASI RIWAYAT PANGAN BAYI
# ==========================================

def get_baby_food_history(
    db: Session,
    baby_id: int,
):
    """
    Menggabungkan seluruh riwayat pengenalan
    pangan dan respons untuk satu bayi.
    """

    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    if baby is None:
        return None

    introductions = db.query(
        FoodIntroduction
    ).filter(
        FoodIntroduction.baby_id == baby_id
    ).all()

    history = {}

    for introduction in introductions:

        food = db.query(FoodItem).filter(
            FoodItem.food_id == introduction.food_id
        ).first()

        if food is None:
            continue

        if food.food_id not in history:

            history[food.food_id] = {
                "food_id": food.food_id,
                "food_name": food.name,
                "ingredients": food.ingredients or "",
                "response_statuses": [],
                "response_details": [],
                "introduction_count": 0,
                "response_count": 0,
                "introductions_without_response": 0,
            }

        item = history[food.food_id]

        item["introduction_count"] += 1

        responses = db.query(
            FoodResponse
        ).filter(
            FoodResponse.introduction_id
            == introduction.introduction_id
        ).order_by(
            FoodResponse.recorded_at.desc()
        ).all()

        if not responses:

            item[
                "introductions_without_response"
            ] += 1

            continue

        for response in responses:

            classification = (
                classify_food_response_detail(
                    response
                )
            )

            status = classification["status"]

            item["response_statuses"].append(
                status
            )

            item["response_count"] += 1

            item["response_details"].append({

                "response_id": response.response_id,

                "introduction_id": (
                    introduction.introduction_id
                ),

                "observed_response": (
                    response.observed_response
                ),

                "caregiver_notes": (
                    response.caregiver_notes
                ),

                "symptom_category": (
                    response.symptom_category
                ),

                "severity": response.severity,

                "onset_minutes": (
                    response.onset_minutes
                ),

                "review_status": (
                    response.review_status
                ),

                "classification": status,

                "urgency": (
                    classification["urgency"]
                ),

                "reason": (
                    classification["reason"]
                ),

                "recorded_at": (
                    response.recorded_at.isoformat()
                    if response.recorded_at
                    else None
                ),
            })

    # --------------------------------------
    # AGREGASI STATUS AKHIR SETIAP PANGAN
    # --------------------------------------

    for item in history.values():

        statuses = item["response_statuses"]

        if "tanda_bahaya_darurat" in statuses:

            item["history_status"] = (
                "tanda_bahaya_darurat"
            )

        elif "perlu_ditinjau" in statuses:

            item["history_status"] = (
                "perlu_ditinjau"
            )

        elif (
            statuses
            and all(
                status == "tercatat_tanpa_reaksi"
                for status in statuses
            )
            and item["introductions_without_response"] == 0
        ):

            item["history_status"] = (
                "tercatat_tanpa_reaksi"
            )

        elif not statuses:

            item["history_status"] = (
                "belum_ada_respons"
            )

        else:

            item["history_status"] = (
                "respons_belum_jelas"
            )

    return list(history.values())


# ==========================================
# 5. PEMERIKSAAN KEAMANAN BERDASARKAN RIWAYAT
# ==========================================

def check_food_safety(
    db: Session,
    baby_id: int,
    food_id: int,
):
    """
    Memeriksa riwayat pangan tertentu.

    Tidak memberikan diagnosis alergi.
    """

    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    if baby is None:

        return {
            "found": False,
            "status": "profil_tidak_ditemukan",
            "message": "Profil bayi tidak ditemukan.",
        }

    food = db.query(FoodItem).filter(
        FoodItem.food_id == food_id
    ).first()

    if food is None:

        return {
            "found": False,
            "status": "pangan_tidak_ditemukan",
            "message": "Bahan pangan tidak ditemukan.",
        }

    history = get_baby_food_history(
        db,
        baby_id,
    )

    food_history = next(
        (
            item for item in history
            if item["food_id"] == food_id
        ),
        None,
    )

    if food_history is None:

        return {
            "found": True,
            "food_id": food.food_id,
            "food_name": food.name,
            "status": "belum_ada_riwayat",
            "requires_review": False,
            "emergency_alert": False,
            "message": (
                "Pangan belum tercatat pernah diberikan "
                "kepada bayi. Belum ada bukti respons "
                "langsung dari riwayat pangan."
            ),
            "recommended_action": (
                "Periksa usia, tekstur, komposisi, "
                "dan aturan keselamatan lainnya."
            ),
        }

    status = food_history["history_status"]

    decisions = {

        "tanda_bahaya_darurat": {
            "requires_review": True,
            "emergency_alert": True,
            "message": (
                "Riwayat mencatat tanda bahaya atau "
                "respons berat. Jangan berikan ulang "
                "pangan ini. Segera cari pertolongan "
                "medis darurat."
            ),
            "recommended_action": (
                "Segera menuju IGD atau hubungi "
                "layanan gawat darurat setempat."
            ),
        },

        "perlu_ditinjau": {
            "requires_review": True,
            "emergency_alert": False,
            "message": (
                "Terdapat catatan gejala yang perlu "
                "dinilai tenaga kesehatan. Pangan "
                "ditahan dari rekomendasi."
            ),
            "recommended_action": (
                "Hentikan pemberian pangan tersebut "
                "sementara dan konsultasikan dengan "
                "dokter sebelum mencoba kembali."
            ),
        },

        "respons_belum_jelas": {
            "requires_review": True,
            "emergency_alert": False,
            "message": (
                "Respons bayi belum dapat ditentukan "
                "berdasarkan catatan yang tersedia."
            ),
            "recommended_action": (
                "Lengkapi pengamatan dan minta "
                "penilaian tenaga kesehatan jika "
                "terdapat kekhawatiran."
            ),
        },

        "belum_ada_respons": {
            "requires_review": True,
            "emergency_alert": False,
            "message": (
                "Pangan pernah dicatat diberikan, "
                "tetapi belum ada respons yang tercatat."
            ),
            "recommended_action": (
                "Lengkapi catatan respons pangan."
            ),
        },

        "tercatat_tanpa_reaksi": {
            "requires_review": False,
            "emergency_alert": False,
            "message": (
                "Pengasuh pernah mencatat tidak ada "
                "reaksi yang diamati. Catatan ini "
                "bukan jaminan keamanan pangan."
            ),
            "recommended_action": (
                "Gunakan riwayat ini sebagai informasi "
                "pengamatan, bukan diagnosis medis."
            ),
        },
    }

    decision = decisions.get(
        status,
        {
            "requires_review": True,
            "emergency_alert": False,
            "message": "Riwayat pangan belum dapat ditentukan.",
            "recommended_action": (
                "Periksa kembali catatan pengenalan pangan."
            ),
        }
    )

    return {

        "found": True,

        "food_id": food.food_id,

        "food_name": food.name,

        "status": status,

        "requires_review": decision[
            "requires_review"
        ],

        "emergency_alert": decision[
            "emergency_alert"
        ],

        "message": decision["message"],

        "recommended_action": (
            decision["recommended_action"]
        ),

        "response_details": (
            food_history["response_details"]
        ),

        "note": (
            "Klasifikasi berdasarkan pengamatan "
            "pengasuh. Sistem tidak mendiagnosis alergi."
        ),
    }
