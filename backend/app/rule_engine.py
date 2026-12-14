
import json
from calendar import monthrange
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
RULES_PATH = BASE_DIR / "app" / "data" / "who_rules.json"

# Aturan yang evaluatornya sudah tersedia.
EXECUTABLE_RULE_IDS = {"WHO-04"}

READY_STATUS = "siap_dieksekusi"
MINIMUM_MPASI_AGE_DAYS = 180


# ======================================
# LOAD KNOWLEDGE BASE
# ======================================

def load_rules():

    if not RULES_PATH.exists():
        raise FileNotFoundError(
            f"File aturan tidak ditemukan: {RULES_PATH}"
        )

    with open(RULES_PATH, "r", encoding="utf-8") as file:
        rules = json.load(file)

    if not isinstance(rules, list):
        raise ValueError(
            "Format who_rules.json harus berupa list."
        )

    rule_ids = set()

    for rule in rules:

        if not isinstance(rule, dict):
            raise ValueError("Setiap aturan harus berupa object.")

        rule_id = rule.get("rule_id")

        if not rule_id:
            raise ValueError("Setiap aturan wajib memiliki rule_id.")

        if rule_id in rule_ids:
            raise ValueError(f"ID aturan duplikat: {rule_id}")

        rule_ids.add(rule_id)

    return rules


# ======================================
# RULE SUMMARY
# ======================================

def get_rules_summary():

    rules = load_rules()

    status_counts = {}

    for rule in rules:

        status = rule.get(
            "execution_status",
            "tidak_diketahui"
        )

        status_counts[status] = (
            status_counts.get(status, 0) + 1
        )

    return {
        "total_rules": len(rules),
        "status_counts": status_counts,
        "available_fields": (
            list(rules[0].keys()) if rules else []
        )
    }


def print_rules_detail():

    for rule in load_rules():

        print("=" * 60)
        print("ID:", rule.get("rule_id"))
        print("Nama:", rule.get("rule_name"))
        print("Asal:", rule.get("rule_origin"))
        print("Deskripsi:", rule.get("rule_description"))
        print("Jenis:", rule.get("rule_type"))
        print("Status:", rule.get("execution_status"))


def get_all_rules():
    return load_rules()


def get_rules_by_status(status: str):

    return [
        rule for rule in load_rules()
        if rule.get("execution_status") == status
    ]


# ======================================
# RULE ENGINE READINESS
# ======================================

def get_rule_readiness():

    rules = load_rules()

    status_counts = {}
    type_counts = {}

    executable_rules = []

    for rule in rules:

        status = rule.get(
            "execution_status",
            "tidak_diketahui"
        )

        rule_type = rule.get(
            "rule_type",
            "tidak_diketahui"
        )

        status_counts[status] = (
            status_counts.get(status, 0) + 1
        )

        type_counts[rule_type] = (
            type_counts.get(rule_type, 0) + 1
        )

        if (
            rule.get("rule_id") in EXECUTABLE_RULE_IDS
            and status == READY_STATUS
        ):
            executable_rules.append(rule)

    return {
        "total_rules": len(rules),
        "executable_rules": len(executable_rules),
        "is_ready": len(executable_rules) > 0,
        "status_counts": status_counts,
        "type_counts": type_counts,
        "recommendation_available": False,
        "scope": (
            "Pemeriksaan usia awal MPASI. "
            "Belum merupakan persetujuan keamanan "
            "atau rekomendasi makanan akhir."
        )
    }


# ======================================
# RULE EVALUATOR
# ======================================

def evaluate_rules(age_days: int | None):

    rules = load_rules()

    age_rule = next(
        (
            rule for rule in rules
            if rule.get("rule_id") == "WHO-04"
        ),
        None
    )

    if age_rule is None:

        return {
            "decision": "ENGINE_NOT_READY",
            "can_continue": False,
            "message": "Aturan WHO-04 tidak ditemukan."
        }

    if age_rule.get("execution_status") != READY_STATUS:

        return {
            "decision": "ENGINE_NOT_READY",
            "can_continue": False,
            "message": (
                "Aturan WHO-04 belum berstatus "
                "siap_dieksekusi."
            )
        }

    if age_days is None:

        return {
            "decision": "NEEDS_PROFILE_DATA",
            "can_continue": False,
            "message": (
                "Tanggal lahir bayi diperlukan "
                "untuk memeriksa usia MPASI."
            )
        }

    try:
        age_days = int(age_days)

    except (ValueError, TypeError):

        return {
            "decision": "INVALID_AGE",
            "can_continue": False,
            "message": "Usia bayi tidak valid."
        }

    if age_days < 0:

        return {
            "decision": "INVALID_AGE",
            "can_continue": False,
            "message": "Usia bayi tidak boleh negatif."
        }

    # Pemeriksaan usia minimum MPASI.

    if age_days < MINIMUM_MPASI_AGE_DAYS:

        return {
            "decision": "HOLD_MPASI_RECOMMENDATION",
            "can_continue": False,

            "age_days": age_days,

            "rule_results": [
                {
                    "rule_id": "WHO-04",
                    "rule_name": age_rule["rule_name"],
                    "status": "NOT_ELIGIBLE_BY_AGE",
                    "message": (
                        "Bayi belum mencapai usia "
                        "180 hari untuk memulai MPASI."
                    )
                }
            ],

            "message": (
                "Rekomendasi MPASI ditahan karena "
                "usia bayi belum mencapai sekitar "
                "6 bulan atau 180 hari."
            )
        }

    # Lolos pemeriksaan usia awal.
    # Belum berarti makanan dinyatakan aman.

    return {
        "decision": "CONTINUE_TO_SAFETY_CHECKS",
        "can_continue": True,

        "age_days": age_days,

        "rule_results": [
            {
                "rule_id": "WHO-04",
                "rule_name": age_rule["rule_name"],
                "status": "AGE_CHECK_PASSED",
                "message": (
                    "Usia bayi telah mencapai "
                    "180 hari."
                )
            }
        ],

        "message": (
            "Pemeriksaan usia awal MPASI terpenuhi. "
            "Lanjutkan pemeriksaan tekstur, riwayat "
            "pangan, dan aturan keselamatan lainnya."
        ),

        "medical_safety_confirmed": False
    }


WHO_GUIDELINE_URL = "https://www.who.int/publications/i/item/9789240081864"


WHO_FEEDING_URL = "https://www.who.int/health-topics/complementary-feeding"


def feeding_guidance(months):
    """Panduan populasi WHO, bukan uji kemampuan menelan individu."""
    if months < 8:
        texture = (
            "Sekitar 6 bulan, contoh tekstur awal meliputi makanan yang "
            "dihaluskan, dilumatkan atau semipadat."
        )
    elif months < 12:
        texture = (
            "Sekitar 8 bulan, sebagian besar bayi juga mulai mampu makan "
            "makanan yang bisa dipegang sendiri. Sesuaikan dengan kemampuan anak."
        )
    else:
        texture = (
            "Sekitar 12 bulan, sebagian besar anak dapat makan jenis makanan "
            "keluarga. Sesuaikan tekstur dan utamakan makanan padat zat gizi."
        )
    return {
        "texture": texture,
        "frequency": (
            "Umumnya 2–3 kali pemberian MPASI sehari pada usia 6–8 bulan."
            if months < 9 else
            "Umumnya 3–4 kali pemberian MPASI sehari pada usia 9–23 bulan."
        ),
        "precaution": "Tingkatkan tekstur bertahap. Hindari bentuk yang berisiko tersedak, seperti wortel mentah.",
        "source": WHO_FEEDING_URL,
    }


def food_education(food_name):
    """Catatan bentuk penyajian. Tidak ada batas umur baru per bahan."""
    if food_name.casefold() == "wortel":
        return {
            "record_id": "WHO-Complementary-Feeding",
            "source": WHO_FEEDING_URL,
            "message": "Hindari wortel mentah karena risiko tersedak. Periksa bentuk dan teksturnya.",
        }
    if food_name.casefold() not in {"kacang tanah", "kacang kedelai"}:
        return None
    return {
        "record_id": "WHO-CF-007",
        "section": "3.4.1",
        "source": WHO_GUIDELINE_URL,
        "message": (
            "Perhatikan risiko tersedak pada bentuk sajian kacang. Jangan berikan "
            "kacang utuh. Cara penyajian untuk anak ini belum dinilai."
        ),
    }


def assess_profile_age(birth_date, today):
    """WHO-04 memakai hari. Batas cakupan 24 bulan memakai ulang tahun."""
    days = (today - birth_date).days if birth_date else None
    result = evaluate_rules(days)
    months = None
    if days is not None and days >= 0:
        months = (today.year - birth_date.year) * 12 + today.month - birth_date.month
        if today.day < min(birth_date.day, monthrange(today.year, today.month)[1]):
            months -= 1
        if months >= 24:
            result = {
                "decision": "OUTSIDE_GUIDELINE_SCOPE",
                "can_continue": False,
                "message": (
                    "Usia anak sudah mencapai 24 bulan. Panduan MPASI yang digunakan "
                    "di sini mencakup usia 6–23 bulan. Daftar personal tidak ditampilkan."
                ),
            }
    return {
        **result,
        "age_days": days,
        "age_months": months,
        "guidance": feeding_guidance(months) if result["can_continue"] else None,
        "medical_safety_confirmed": False,
        "source": {
            "title": "WHO 2023 · MPASI usia 6–23 bulan · Rekomendasi 3",
            "url": WHO_GUIDELINE_URL,
            "section": "3.3.1",
            "record_id": "WHO-CF-004",
        },
    }
