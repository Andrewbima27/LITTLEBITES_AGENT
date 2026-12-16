
import json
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


def assess_profile_age(birth_date, today=None):
    """Keep WHO-04's 180-day minimum and restrict searches to completed months 6–23."""
    from calendar import monthrange
    from datetime import date

    today = today or date.today()
    days = (today - birth_date).days if birth_date else None
    result = evaluate_rules(days)
    result.update(age_days=days, months=None, medical_safety_confirmed=False)
    if days is None or days < 0:
        result.update(can_continue=False, message="Periksa tanggal lahir anak di Profil Bayi.")
        return result

    months = (today.year - birth_date.year) * 12 + today.month - birth_date.month
    anniversary = min(birth_date.day, monthrange(today.year, today.month)[1])
    months -= int(today.day < anniversary)
    result["months"] = months
    if months < 6 or months >= 24:
        message = (
            "Belum waktunya memulai MPASI. WHO menganjurkan MPASI mulai usia 6 bulan."
            if months < 6 else
            "Usia anak sudah di luar cakupan rekomendasi LITTLEBITES (6–23 bulan). "
            "Tetap berikan makanan keluarga bergizi seimbang sesuai kemampuan anak."
        )
        result.update(can_continue=False, decision="HOLD_MPASI_RECOMMENDATION", message=message)
        result.setdefault("rule_results", []).append({
            "rule_id": "APP_AGE_RANGE", "rule_name": "Cakupan usia LITTLEBITES",
            "status": "OUT_OF_SCOPE", "message": message,
        })
    return result
