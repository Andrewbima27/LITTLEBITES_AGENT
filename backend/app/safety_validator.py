import re

from sqlalchemy.orm import Session, selectinload

from app.models import (
    BabyProfile,
    FoodItem,
    FoodIntroduction,
    FoodResponse,
    FoodPrecaution,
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
    "n/a",
    "na",
    "belum_diisi",
}

NO_REACTION_PHRASES = {
    "tidak ada reaksi",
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
    "tidak ada perubahan",
    "tidak ada perubahan yang diamati",
    "tidak ada perubahan atau efek",
    "tidak terlihat perubahan",
    "tidak terlihat gejala",
}

SYMPTOM_KEYWORDS = {
    "alergi",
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
    "anafilaksis",
    "anafilaktik",
    "sesak",
    "tidak bisa bernapas",
    "tidak bisa bernafas",
    "kesulitan bernapas",
    "kesulitan bernafas",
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
    "sesak nafas",
    "nafas sulit",
    "sulit menelan",
    "bengkak tenggorokan",
    "bengkak lidah",
    "pembengkakan lidah",
    "pembengkakan tenggorokan",
    "tidak merespons",
    "tidak merespon",
    "kulit membiru",
    "lidah membiru",
    "lemas lunglai",
    "tidak responsif",
}

EMERGENCY_CATEGORIES = {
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

# Negasi berlaku dalam satu klausa dan satu kolom pengamatan saja.
CLAUSE_BREAK = re.compile(
    r"[,;.!?\n]|\b(?:tetapi|namun|tapi|sedangkan|melainkan|malah|justru|lalu|kemudian)\b"
)
NEGATION_PATTERN = re.compile(
    r"\b(?:tidak|tak|ga|gak|nggak|enggak|belum|tanpa)"
    r"(?:\s+(?:ada|muncul|mengalami|terlihat|menunjukkan|timbul|disertai|terjadi))?\s*$"
)
UNCERTAINTY = re.compile(
    r"\b(?:(?:belum|tidak|kurang|gak|nggak) (?:yakin|jelas|tahu|pasti|diketahui|"
    r"(?:dapat |bisa )?dipastikan)|mungkin|sepertinya|ragu)\b"
)
EMERGENCY_ACTION = (
    "Jika tanda bahaya sedang terjadi atau muncul kembali, segera ke IGD "
    "atau hubungi layanan gawat darurat setempat. Jangan menunggu jawaban chat. "
    "Jangan berikan ulang pangan yang dicurigai tanpa arahan dokter."
)


def normalize_text(value):
    return " ".join(str(value or "").lower().split())


def has_positive_keyword(text, keywords):
    for clause in CLAUSE_BREAK.split(text.lower()):
        for keyword in keywords:
            for match in re.finditer(r"\b" + re.escape(keyword) + r"\b", clause):
                if not NEGATION_PATTERN.search(clause[:match.start()]):
                    return True
    return False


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

    combined_text = "; ".join((observed, caregiver_notes))

    review_status = normalize_text(
        response.review_status
    )


    # --------------------------------------
    # A. DETEKSI TANDA BAHAYA DARURAT
    # --------------------------------------

    emergency_category = (
        symptom in EMERGENCY_CATEGORIES
    )

    emergency_text = has_positive_keyword(
        combined_text,
        EMERGENCY_KEYWORDS,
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

    symptom_text = has_positive_keyword(
        re.sub(r"\breaksi alergi\b", "alergi", combined_text),
        SYMPTOM_KEYWORDS,
    )

    reported_severity = (
        severity in {"ringan", "sedang", "moderate", "mild"}
    )

    if (
        structured_symptom
        or symptom_text
        or reported_severity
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
        phrase in combined_text
        for phrase in NO_REACTION_PHRASES
    )

    if UNCERTAINTY.search(combined_text) or "?" in combined_text:
        return {
            "status": "respons_belum_jelas",
            "urgency": "tidak_diketahui",
            "reason": "Catatan masih mengandung ketidakpastian. Mohon klarifikasi.",
        }

    # Penyangkalan satu gejala saja tidak menyingkirkan gejala lain.
    if explicit_no_reaction:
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

class HistoryUnavailable(Exception):
    """Riwayat tidak dapat dipastikan, jangan lanjutkan rekomendasi."""


PRECAUTIONS = {
    "suspected": ("REVIEW", "Dugaan pemicu dari pengasuh. Jangan berikan ulang tanpa penilaian dokter."),
    "doctor_review": ("REVIEW", "Pengasuh melaporkan arahan dokter untuk meninjau bahan atau bentuk tertentu. Klarifikasi sebelum pemberian."),
    "doctor_avoid_all_forms": ("BLOCK", "Pengasuh melaporkan diagnosis dan arahan dokter untuk menghindari bahan ini dalam semua bentuk. Ikuti arahan dokter."),
}


def load_precautions(db, baby_id):
    result = {}
    for row in db.query(FoodPrecaution).filter_by(baby_id=baby_id):
        if not row.food or (row.trigger_id and not row.trigger) or row.kind not in PRECAUTIONS:
            raise HistoryUnavailable()
        decision, message = PRECAUTIONS[row.kind]
        result[row.food_id] = {
            "food_id": row.food_id, "food_name": row.food.name, "kind": row.kind,
            "trigger_id": row.trigger_id, "trigger_name": row.trigger.name if row.trigger else None,
            "decision": decision, "message": message, "recorded_at": row.recorded_at,
        }
    return result


def get_baby_food_history(
    db: Session,
    baby_id: int,
) -> list[dict] | None:
    """
    Menggabungkan seluruh riwayat pengenalan
    pangan dan respons untuk satu bayi.
    """

    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    if baby is None:
        return None

    introductions = (
        db.query(FoodIntroduction)
        .options(
            selectinload(FoodIntroduction.food),
            selectinload(FoodIntroduction.responses),
        )
        .filter(FoodIntroduction.baby_id == baby_id)
        .all()
    )
    history = {}
    for introduction in introductions:
        food = introduction.food
        if food is None:
            raise HistoryUnavailable("Referensi pangan tidak ditemukan.")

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

        responses = sorted(
            introduction.responses,
            key=lambda row: (row.recorded_at, row.response_id),
            reverse=True,
        )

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

    if history is None:
        raise HistoryUnavailable()

    emergency = next((row for row in history if row["history_status"] == "tanda_bahaya_darurat"), None)
    if emergency:
        return {**history_decision(emergency), "recommendation_eligibility": "BLOCK",
                "requested_food_id": food_id}

    precaution = load_precautions(db, baby_id).get(food_id)
    if precaution:
        return {
            "found": True, "food_id": food_id, "food_name": food.name,
            "status": "pembatasan_tercatat", "requires_review": True, "emergency_alert": False,
            "recommendation_eligibility": precaution["decision"],
            "message": precaution["message"], "recommended_action": precaution["message"],
        }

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
            "recommendation_eligibility": "REVIEW",
            "requires_review": True,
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

    return history_decision(food_history)


def history_decision(food_history):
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
                EMERGENCY_ACTION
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

        "food_id": food_history["food_id"],

        "food_name": food_history["food_name"],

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
