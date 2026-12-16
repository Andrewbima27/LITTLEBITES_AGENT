from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy import func

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from app.search_engine import food_search_engine
from app.rule_engine import (
    get_all_rules,
    get_rules_by_status,
    get_rule_readiness,
    assess_profile_age
)
from app.data_loader import (
    get_food_list,
    get_food_composition
)
from app.database import get_db
from app.models import (
    User,
    BabyProfile,
    FoodItem,
    FoodIntroduction,
    FoodResponse
)

from app.schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse,
    BabyProfileCreate,
    BabyProfileResponse,
    FoodIntroductionCreate,
    FoodIntroductionResponse,
    FoodResponseCreate,
    SavedFoodResponse
)

from fastapi.middleware.cors import CORSMiddleware
from app.safety_validator import (
    check_food_safety,
    classify_food_response,
    get_baby_food_history as get_safety_food_history,
)

from app.personalized_recommender import (
    recommend_personalized,
    get_baby_food_history,
    compare_food_similarity,
)

import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(
    title="LITTLEBITES API",
    description="Backend aplikasi edukasi MPASI LITTLEBITES",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ======================================
# AUTENTIKASI DAN OTORISASI
# ======================================

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Silakan login terlebih dahulu."
        )

    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Token tidak valid atau sudah kedaluwarsa."
        )

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Identitas pengguna tidak ditemukan."
        )

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Identitas pengguna tidak valid."
        )

    user = db.query(User).filter(
        User.user_id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Akun tidak ditemukan."
        )

    return user


def get_current_admin(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Akses khusus administrator."
        )

    return current_user


def require_baby_owner(
    db: Session,
    baby_id: int,
    user_id: int
):

    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    if baby is None or baby.user_id != user_id:
        raise HTTPException(
            status_code=404,
            detail="Profil bayi tidak ditemukan."
        )

    return baby


@app.get("/")
def home():
    return {"message": "LITTLEBITES API berhasil dijalankan"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/foods")
def foods():
    try:
        food_list = get_food_list()
        return {"total": len(food_list), "foods": food_list}
    except FileNotFoundError as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/foods/{food_name}/composition")
def food_composition(food_name: str):
    try:
        result = get_food_composition(food_name)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Bahan pangan tidak ditemukan."
            )

        return {
            "food_name": food_name,
            "total_parameters": len(result),
            "data": result
        }
    except FileNotFoundError as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/search")
def search_food(q: str, top_n: int = 5):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Kata kunci tidak boleh kosong.")

    if top_n < 1 or top_n > 22:
        raise HTTPException(status_code=400, detail="top_n harus 1 sampai 22.")

    results = food_search_engine.search(q, top_n)

    return {
        "query": q,
        "total_results": len(results),
        "results": results,
        "method": "TF-IDF + Cosine Similarity",
        "note": "Skor menunjukkan kemiripan teks, bukan keamanan atau kelayakan MPASI."
    }


@app.get("/rules")
def rules():
    data = get_all_rules()
    return {"total": len(data), "rules": data}


@app.get("/rules/status/{status}")
def rules_by_status(status: str):
    data = get_rules_by_status(status)
    return {"status": status, "total": len(data), "rules": data}


@app.get("/recommendations/search")
def search_recommendation_candidates(
    baby_id: int,
    q: str = "",
    top_n: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if top_n < 1 or top_n > 22:
        raise HTTPException(
            status_code=400,
            detail="top_n harus 1 sampai 22.",
        )

    baby = require_baby_owner(
        db=db,
        baby_id=baby_id,
        user_id=current_user.user_id
    )

    if baby is None:
        raise HTTPException(
            status_code=404,
            detail="Profil bayi tidak ditemukan.",
        )


    # ======================================
    # STAGE 1: WHO AGE ELIGIBILITY CHECK
    # ======================================

    age_assessment = assess_profile_age(baby.birth_date)
    age_days = age_assessment["age_days"]

    # ======================================
    # STAGE 1A: GLOBAL EMERGENCY SAFETY GATE
    # ======================================

    safety_history = get_safety_food_history(
        db=db,
        baby_id=baby_id,
    )
    if safety_history is None:
        raise HTTPException(status_code=503, detail="Riwayat belum dapat diperiksa. Coba lagi.")

    emergency_foods = [
        {
            "food_id": item["food_id"],
            "food_name": item["food_name"],
        }
        for item in safety_history
        if item.get("history_status") == "tanda_bahaya_darurat"
    ]

    if emergency_foods:
        return {
            "baby_id": baby_id,
            "baby_name": baby.nickname,
            "age_days": age_days,
            "age_assessment": age_assessment,
            "query": q,

            "total_candidates": 0,
            "total_recommended": 0,
            "total_not_recommended": 0,
            "total_similarity_warning": 0,

            "candidates": [],

            "recommendation_status": (
                "ditahan_oleh_safety_validator"
            ),

            "safety_assessment": {
                "status": "tanda_bahaya_darurat",
                "urgency": "darurat",
                "requires_review": True,
                "emergency_alert": True,

                "affected_foods": emergency_foods,

                "message": (
                    "Riwayat respons memuat catatan tanda bahaya. "
                    "Rekomendasi makanan dihentikan sementara."
                ),

                "recommended_action": (
                    "Jangan berikan ulang pangan yang tercatat. "
                    "Jika bayi sedang mengalami atau kembali mengalami "
                    "kesulitan bernapas, pembengkakan lidah atau "
                    "tenggorokan, pingsan, atau tidak responsif, segera "
                    "cari pertolongan medis darurat. Konsultasikan "
                    "dengan dokter sebelum mempertimbangkan pemberian "
                    "ulang pangan tersebut."
                ),
            },

            "message": (
                "Rekomendasi LITTLEBITES ditahan karena riwayat "
                "mencatat tanda bahaya. Diperlukan penilaian tenaga "
                "kesehatan sebelum proses rekomendasi dilanjutkan."
            ),

            "medical_safety_confirmed": False,
        }


    # Hentikan proses jika pemeriksaan usia gagal.

    if not age_assessment["can_continue"]:

        return {
            "baby_id": baby_id,
            "baby_name": baby.nickname,

            "age_days": age_days,

            "age_assessment": age_assessment,

            "total_candidates": 0,
            "total_recommended": 0,
            "total_not_recommended": 0,
            "total_similarity_warning": 0,

            "candidates": [],

            "recommendation_status": (
                "ditahan_oleh_rule_engine"
            ),

            "message": age_assessment["message"],

            "medical_safety_confirmed": False
        }

    # ======================================
    # STAGE 2: CONTINUE TO PERSONALIZATION
    # ======================================


    history = get_baby_food_history(
        db=db,
        baby_id=baby_id,
    ) or {}

    if not q.strip() and not history:
        raise HTTPException(
            status_code=400,
            detail=(
                "Masukkan kata kunci atau catat "
                "riwayat pangan terlebih dahulu."
            ),
        )

    candidates = recommend_personalized(
        db=db,
        baby_id=baby_id,
        query=q,
        top_n=top_n,
    )

    for candidate in candidates:

        safety = check_food_safety(
            db=db,
            baby_id=baby_id,
            food_id=candidate["food_id"],
        )

        candidate["history_safety_status"] = (
            safety["status"]
        )

        candidate["history_safety_message"] = (
            safety["message"]
        )

        # Keputusan berdasarkan riwayat langsung.
        # Pangan yang sudah tercatat tidak boleh
        # dianggap sebagai kandidat pangan baru.

        already_recorded = (
            candidate.get("personalization_status")
            == "sudah_tercatat"
        )

        history_is_eligible = (
            not already_recorded
            and safety["status"] in {
                "belum_ada_riwayat",
                "tercatat_tanpa_reaksi",
            }
        )

        candidate["eligible_for_recommendation"] = (
            history_is_eligible
        )

        candidate["eligible_for_consideration"] = (
            history_is_eligible
        )

        candidate["safety_status"] = safety["status"]

        if already_recorded:

            candidate["recommendation_decision"] = (
                "sudah_tercatat"
            )

            candidate["safety_message"] = (
                "Pangan ini sudah tercatat dalam riwayat bayi. "
                "Periksa kembali catatan respons sebelumnya."
            )

        elif history_is_eligible:

            candidate["recommendation_decision"] = (
                "kandidat_untuk_dipertimbangkan"
            )

            candidate["safety_message"] = (
                "Belum terdapat catatan respons langsung "
                "yang perlu ditinjau untuk pangan ini. "
                "Status ini bukan jaminan keamanan."
            )

        else:

            candidate["recommendation_decision"] = (
                "perlu_ditinjau_berdasarkan_riwayat"
            )

            candidate["safety_message"] = safety["message"]


        # Informasi kemiripan tidak mengubah keputusan keamanan.
        candidate["similarity_note"] = (
            "Kemiripan komposisi gizi hanya menunjukkan "
            "kesamaan nilai parameter gizi dalam dataset. "
            "Kemiripan ini tidak membuktikan kesamaan protein "
            "alergen dan tidak menentukan alergi."
        )

        food = db.query(FoodItem).filter(
            FoodItem.food_id == candidate["food_id"]
        ).first()

        candidate["category"] = (
            food.food_group
            if food and food.food_group
            else candidate.get(
                "category",
                "Kategori belum tersedia",
            )
        )

    total_consideration = sum(
        1 for item in candidates
        if item["eligible_for_recommendation"]
    )

    total_history_warning = (
        len(candidates) - total_consideration
    )

    total_similarity_warning = sum(
        1 for item in candidates
        if item.get("similarity_warning", False)
    )


    # ======================================
    # STATUS MODE PERSONALISASI
    # ======================================

    has_personalized_candidates = any(
        item.get("personalization_status") in {
            "pencarian_dan_kemiripan_komposisi",
            "kemiripan_dengan_pangan_tanpa_reaksi",
        }
        for item in candidates
    )


    # ======================================
    # STATUS MODE PERSONALISASI
    # ======================================

    has_personalized_candidates = any(
        item.get("personalization_status") in {
            "pencarian_dan_kemiripan_komposisi",
            "kemiripan_dengan_pangan_tanpa_reaksi",
        }
        for item in candidates
    )

    if total_consideration > 0:

        if has_personalized_candidates:
            recommendation_status = (
                "kandidat_berhasil_dipersonalisasi"
            )
        else:
            recommendation_status = (
                "hasil_pencarian_tfidf"
            )

    elif candidates:

        recommendation_status = (
            "kandidat_ditemukan_dengan_peringatan"
        )

    else:

        recommendation_status = "belum_ada_kandidat"


    # ======================================
    # PENJELASAN HASIL
    # ======================================

    if has_personalized_candidates:

        result_message = (
            "Pencarian menggunakan TF-IDF untuk menemukan "
            "kandidat pangan. Cosine Similarity digunakan "
            "untuk membandingkan komposisi gizi kandidat "
            "dengan referensi pangan dalam riwayat bayi. "
            "Safety Validator memeriksa catatan respons "
            "langsung. Kemiripan gizi bukan bukti keamanan "
            "atau alergi silang. Hasil tetap memerlukan "
            "pertimbangan orang tua dan tenaga kesehatan."
        )

    elif candidates:

        result_message = (
            "Pencarian menggunakan TF-IDF berdasarkan "
            "kata kunci. Hasil ini merupakan pencarian "
            "kandidat dan belum menggunakan referensi "
            "riwayat pangan untuk personalisasi. "
            "Belum adanya catatan reaksi langsung bukan "
            "jaminan keamanan pangan. Pertimbangkan "
            "panduan tenaga kesehatan."
        )

    else:

        result_message = (
            "Belum ditemukan kandidat pangan yang sesuai "
            "dengan pencarian dan kriteria sistem."
        )


    # ======================================
    # FINAL RESPONSE
    # ======================================

    return {
        "baby_id": baby_id,
        "baby_name": baby.nickname,

        "age_days": age_days,
        "age_assessment": age_assessment,

        "query": q,

        "total_candidates": len(candidates),

        "total_recommended": total_consideration,

        "total_not_recommended": total_history_warning,

        "total_similarity_warning": total_similarity_warning,

        "candidates": candidates,

        "recommendation_status": recommendation_status,

        "message": result_message,

        "medical_safety_confirmed": False,
    }


# ======================================
# LOGIN
# ======================================

@app.post("/auth/login", response_model=TokenResponse)
def login(
    request: UserLogin,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if user is None or not verify_password(
        request.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Email atau password salah.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token({
        "sub": str(user.user_id)
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.user_id,
        "name": user.name,
        "role": user.role
    }


# ======================================
# INFORMASI AKUN YANG SEDANG LOGIN
# ======================================

@app.get("/auth/me")
def get_my_account(
    current_user: User = Depends(get_current_user)
):

    return {
        "user_id": current_user.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password),
        role="user"
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email sudah terdaftar.")

    return new_user


@app.post(
    "/baby-profiles",
    response_model=BabyProfileResponse,
    status_code=201
)
def create_baby_profile(
    profile: BabyProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    new_profile = BabyProfile(
        user_id=current_user.user_id,
        nickname=profile.nickname,
        birth_date=profile.birth_date
    )

    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return new_profile


@app.get(
    "/baby-profiles/{user_id}",
    response_model=list[BabyProfileResponse]
)
def get_baby_profiles(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if user_id != current_user.user_id:
        raise HTTPException(
            status_code=404,
            detail="Data pengguna tidak ditemukan."
        )

    return db.query(BabyProfile).filter(
        BabyProfile.user_id == current_user.user_id
    ).all()

@app.post(
    "/food-introductions",
    response_model=FoodIntroductionResponse,
    status_code=201,
)
def create_food_introduction(
    introduction: FoodIntroductionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == introduction.baby_id
    ).first()

    require_baby_owner(
        db=db,
        baby_id=introduction.baby_id,
        user_id=current_user.user_id
    )

    if baby is None:
        raise HTTPException(
            status_code=404,
            detail="Profil bayi tidak ditemukan."
        )

    food = db.query(FoodItem).filter(
        FoodItem.food_id == introduction.food_id
    ).first()

    if food is None:
        raise HTTPException(
            status_code=404,
            detail="Bahan pangan tidak ditemukan."
        )

    new_introduction = FoodIntroduction(
        baby_id=introduction.baby_id,
        food_id=introduction.food_id,
        introduction_date=introduction.introduction_date,
        notes=introduction.notes
    )

    db.add(new_introduction)
    db.commit()
    db.refresh(new_introduction)

    return new_introduction

@app.get(
    "/food-introductions/{baby_id}",
    response_model=list[FoodIntroductionResponse]
)
def get_food_introductions(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    require_baby_owner(
        db=db,
        baby_id=baby_id,
        user_id=current_user.user_id
    )

    if baby is None:
        raise HTTPException(
            status_code=404,
            detail="Profil bayi tidak ditemukan."
        )

    return db.query(FoodIntroduction).options(
        selectinload(FoodIntroduction.responses)
    ).filter(
        FoodIntroduction.baby_id == baby_id
    ).order_by(
        FoodIntroduction.introduction_date.desc()
    ).all()

@app.post(
    "/food-responses",
    response_model=SavedFoodResponse,
    status_code=201
)
def create_food_response(
    response: FoodResponseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    introduction = db.query(FoodIntroduction).filter(
        FoodIntroduction.introduction_id == response.introduction_id
    ).first()

    if introduction is None:
        raise HTTPException(
            status_code=404,
            detail="Catatan pengenalan pangan tidak ditemukan."
        )

    require_baby_owner(
        db=db,
        baby_id=introduction.baby_id,
        user_id=current_user.user_id
    )

    new_response = FoodResponse(
        introduction_id=response.introduction_id,
        observed_response=response.observed_response,
        caregiver_notes=response.caregiver_notes,
        symptom_category=response.symptom_category,
        onset_minutes=response.onset_minutes,
        severity=response.severity,
        action_taken=response.action_taken,
        review_status="belum_ditinjau"
    )

    db.add(new_response)
    db.commit()
    db.refresh(new_response)

    return new_response

@app.get("/food-items")
def get_food_items(db: Session = Depends(get_db)):
    foods = db.query(FoodItem).order_by(FoodItem.name.asc()).all()

    return [
        {
            "food_id": food.food_id,
            "name": food.name
        }
        for food in foods
    ]

@app.get("/safety/check/{baby_id}/{food_id}")
def safety_check(
    baby_id: int,
    food_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_baby_owner(
        db=db,
        baby_id=baby_id,
        user_id=current_user.user_id
    )

    result = check_food_safety(
        db=db,
        baby_id=baby_id,
        food_id=food_id,
    )

    if not result["found"]:
        raise HTTPException(
            status_code=404,
            detail=result["message"],
        )

    return result


@app.get("/recommendations/history/{baby_id}")
def inspect_baby_food_history(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_baby_owner(
        db=db,
        baby_id=baby_id,
        user_id=current_user.user_id
    )

    history = get_baby_food_history(
        db=db,
        baby_id=baby_id,
    )

    return [
        {
            "food_id": item["food_id"],
            "food_name": item["food_name"],
            "status": item["status"],
        }
        for item in history.values()
    ]

class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
def chat(request: ChatRequest):
    prompt = f"""
    Kamu adalah asisten MPASI LITTLEBITES.
    Jawab dengan bahasa Indonesia yang sederhana dan ramah.

    Berikan informasi umum tentang MPASI bayi usia 6-23 bulan.
    Jangan mendiagnosis penyakit atau menggantikan tenaga kesehatan.
    Jangan menyarankan makanan yang berisiko tersedak.
    Jika pertanyaan menyangkut alergi berat, tersedak, atau kondisi darurat,
    sarankan pengguna segera mencari bantuan medis.

    Pertanyaan pengguna:
    {request.message}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    return {"reply": response.text}

@app.get("/recommendations/similarity-test")
def similarity_test(
    food_a: str,
    food_b: str,
    db: Session = Depends(get_db)
):
    return compare_food_similarity(
        db,
        food_a,
        food_b
    )



# ======================================
# ADMIN DASHBOARD
# ======================================

@app.get("/admin/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):

    # 1. STATISTIK UTAMA

    total_users = db.query(
        func.count(User.user_id)
    ).scalar() or 0

    total_parent_accounts = db.query(
        func.count(User.user_id)
    ).filter(
        User.role == "user"
    ).scalar() or 0

    total_admins = db.query(
        func.count(User.user_id)
    ).filter(
        User.role == "admin"
    ).scalar() or 0

    total_babies = db.query(
        func.count(BabyProfile.baby_id)
    ).scalar() or 0

    total_foods = db.query(
        func.count(FoodItem.food_id)
    ).scalar() or 0

    total_introductions = db.query(
        func.count(FoodIntroduction.introduction_id)
    ).scalar() or 0

    total_responses = db.query(
        func.count(FoodResponse.response_id)
    ).scalar() or 0

    # Count each response once. An introduction without a response counts once until answered.
    observation_counts = {
        "belum_ada_respons": db.query(FoodIntroduction).filter(
            ~FoodIntroduction.responses.any()
        ).count(),
        "tercatat_tanpa_reaksi": 0,
        "perlu_ditinjau": 0,
        "respons_belum_jelas": 0,
        "tanda_bahaya_darurat": 0,
    }
    for response in db.query(FoodResponse).yield_per(200):
        observation_counts[classify_food_response(response)] += 1

    # 2. STATUS PENINJAUAN RESPONS

    review_rows = db.query(
        FoodResponse.review_status,
        func.count(FoodResponse.response_id)
    ).group_by(
        FoodResponse.review_status
    ).all()

    review_summary = [
        {
            "status": status or "belum_dikategorikan",
            "total": total
        }
        for status, total in review_rows
    ]

    pending_reviews = db.query(
        func.count(FoodResponse.response_id)
    ).filter(
        FoodResponse.review_status == "belum_ditinjau"
    ).scalar() or 0

    # 3. RINGKASAN KATEGORI RESPONS

    category_rows = db.query(
        FoodResponse.symptom_category,
        func.count(FoodResponse.response_id)
    ).group_by(
        FoodResponse.symptom_category
    ).all()

    category_summary = [
        {
            "category": category or "tidak_dikategorikan",
            "total": total
        }
        for category, total in category_rows
    ]

    # 4. RINGKASAN TINGKAT KEPARAHAN

    severity_rows = db.query(
        FoodResponse.severity,
        func.count(FoodResponse.response_id)
    ).group_by(
        FoodResponse.severity
    ).all()

    severity_summary = [
        {
            "severity": severity or "tidak_diketahui",
            "total": total
        }
        for severity, total in severity_rows
    ]

    # 5. LIMA PENGGUNA TERBARU

    latest_users = db.query(User).order_by(
        User.user_id.desc()
    ).limit(5).all()

    # 6. SEPULUH CATATAN RESPONS TERBARU

    recent_rows = db.query(
        User.user_id.label("parent_user_id"),
        User.name.label("parent_name"),
        User.email.label("parent_email"),

        BabyProfile.baby_id,
        BabyProfile.nickname,

        FoodItem.food_id,
        FoodItem.name.label("food_name"),

        FoodIntroduction.introduction_date,

        FoodResponse.response_id,
        FoodResponse.observed_response,
        FoodResponse.caregiver_notes,
        FoodResponse.symptom_category,
        FoodResponse.onset_minutes,
        FoodResponse.severity,
        FoodResponse.action_taken,
        FoodResponse.review_status,
        FoodResponse.recorded_at

    ).join(
        BabyProfile,
        BabyProfile.user_id == User.user_id
    ).join(
        FoodIntroduction,
        FoodIntroduction.baby_id == BabyProfile.baby_id
    ).join(
        FoodItem,
        FoodItem.food_id == FoodIntroduction.food_id
    ).join(
        FoodResponse,
        FoodResponse.introduction_id ==
        FoodIntroduction.introduction_id
    ).order_by(
        FoodResponse.recorded_at.desc(), FoodResponse.response_id.desc()
    ).limit(10).all()

    recent_responses = [
        {
            "parent_user_id": row.parent_user_id,
            "parent_name": row.parent_name,
            "parent_email": row.parent_email,

            "baby_id": row.baby_id,
            "baby_name": row.nickname,

            "food_id": row.food_id,
            "food_name": row.food_name,

            "introduction_date": (
                row.introduction_date.isoformat()
                if row.introduction_date else None
            ),

            "response_id": row.response_id,
            "observed_response": row.observed_response,
            "symptom_category": row.symptom_category,
            "onset_minutes": row.onset_minutes,
            "severity": row.severity,
            "action_taken": row.action_taken,
            "review_status": row.review_status,
            "observation_status": classify_food_response(row),

            "recorded_at": (
                row.recorded_at.isoformat()
                if row.recorded_at else None
            )
        }
        for row in recent_rows
    ]

    return {

        "dashboard": {
            "total_users": total_users,
            "total_parent_accounts": total_parent_accounts,
            "total_admins": total_admins,
            "total_babies": total_babies,
            "total_foods": total_foods,
            "total_introductions": total_introductions,
            "total_responses": total_responses,
            "pending_reviews": pending_reviews
        },

        "review_summary": review_summary,
        "observation_counts": observation_counts,

        "category_summary": category_summary,

        "severity_summary": severity_summary,

        "latest_users": [
            {
                "user_id": user.user_id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
            for user in latest_users
        ],

        "recent_responses": recent_responses,

        "admin": {
            "user_id": admin.user_id,
            "name": admin.name,
            "role": admin.role
        },

        "note": (
            "Data respons merupakan catatan pengamatan "
            "pengasuh dan bukan diagnosis medis."
        )
    }


# ======================================
# ADMIN: DAFTAR PENGGUNA
# ======================================

@app.get("/admin/users")
def admin_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):

    users = db.query(User).filter(
        User.role == "user"
    ).order_by(
        User.user_id.desc()
    ).all()

    return {
        "total": len(users),

        "users": [
            {
                "user_id": user.user_id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
            for user in users
        ]
    }


# ======================================
# ADMIN: DETAIL PENGGUNA DAN DATA BAYI
# ======================================

@app.get("/admin/users/{user_id}/detail")
def admin_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):

    user = db.query(User).filter(
        User.user_id == user_id,
        User.role == "user"
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Pengguna tidak ditemukan."
        )

    babies = db.query(BabyProfile).filter(
        BabyProfile.user_id == user_id
    ).all()

    baby_details = []

    total_introductions = 0
    total_responses = 0
    total_pending = 0
    unanswered = 0

    for baby in babies:

        introduction_rows = db.query(
            FoodIntroduction,
            FoodItem
        ).join(
            FoodItem,
            FoodItem.food_id == FoodIntroduction.food_id
        ).filter(
            FoodIntroduction.baby_id == baby.baby_id
        ).order_by(
            FoodIntroduction.introduction_date.desc()
        ).all()

        introduction_details = []

        for introduction, food in introduction_rows:

            responses = db.query(FoodResponse).filter(
                FoodResponse.introduction_id ==
                introduction.introduction_id
            ).order_by(
                FoodResponse.recorded_at.desc()
            ).all()

            response_details = []

            for response in responses:

                response_details.append({
                    "response_id": response.response_id,
                    "observed_response": response.observed_response,
                    "caregiver_notes": response.caregiver_notes,
                    "symptom_category": response.symptom_category,
                    "onset_minutes": response.onset_minutes,
                    "severity": response.severity,
                    "action_taken": response.action_taken,
                    "review_status": response.review_status,
                    "observation_status": classify_food_response(response),
                    "recorded_at": (
                        response.recorded_at.isoformat()
                        if response.recorded_at else None
                    )
                })

                total_responses += 1

                if response.review_status == "belum_ditinjau":
                    total_pending += 1

            if not responses:
                unanswered += 1

            introduction_details.append({

                "introduction_id": introduction.introduction_id,

                "food_id": food.food_id,

                "food_name": food.name,

                "introduction_date": (
                    introduction.introduction_date.isoformat()
                    if introduction.introduction_date else None
                ),

                "notes": introduction.notes,

                "responses": response_details
            })

            total_introductions += 1

        baby_details.append({

            "baby_id": baby.baby_id,

            "nickname": baby.nickname,

            "birth_date": (
                baby.birth_date.isoformat()
                if baby.birth_date else None
            ),

            "total_introductions": len(introduction_details),

            "introductions": introduction_details
        })

    return {

        "user": {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email
        },

        "summary": {
            "total_babies": len(babies),
            "total_introductions": total_introductions,
            "total_responses": total_responses,
            "unanswered": unanswered,
            "pending_reviews": total_pending
        },

        "babies": baby_details,

        "note": (
            "Seluruh respons merupakan pengamatan pengasuh. "
            "Data tidak dapat digunakan sebagai diagnosis alergi."
        )
    }
