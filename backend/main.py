from datetime import date
from fastapi.responses import JSONResponse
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

from app.search_engine import CATEGORY_MAPPING, food_search_engine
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
    FoodResponse,
    FoodPrecaution,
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
    FoodResponseOutput,
    PrecautionCreate,
    ServingCheck,
)

from fastapi.middleware.cors import CORSMiddleware
from app.safety_validator import (
    check_food_safety,
    load_precautions,
    EMERGENCY_ACTION,
    EMERGENCY_KEYWORDS,
    HistoryUnavailable,
    has_positive_keyword,
    history_decision,
    classify_food_response_detail,
    get_baby_food_history as get_safety_food_history,
)

from app.personalized_recommender import (
    recommend_personalized,
    nutrition_references,
    index_history,
    CatalogUnavailable,
    get_baby_food_history,
    compare_food_similarity,
)

from app.education import education_reply
from app.allergen_references import protein_reference
from app.serving_safety import assess_serving, triggers_for_review, SOURCES
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()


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
            "protein_reference": protein_reference(food_name),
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


@app.exception_handler(HistoryUnavailable)
async def unavailable_history(request, exc):
    return JSONResponse(
        status_code=503,
        content={"detail": "Riwayat tidak dapat diperiksa. Daftar personal ditahan."},
    )


def profile_context(db, baby):
    records = get_safety_food_history(db, baby.baby_id)
    history = index_history(records)
    emergency = [
        {"food_id": item["food_id"], "food_name": item["food_name"]}
        for item in records if item["history_status"] == "tanda_bahaya_darurat"
    ]
    age = assess_profile_age(baby.birth_date, date.today())
    context = {
        "baby_id": baby.baby_id,
        "baby_name": baby.nickname,
        "age_days": age["age_days"],
        "age_assessment": age,
        "medical_safety_confirmed": False,
    }
    if emergency:
        context.update(
            recommendation_status="ditahan_oleh_safety_validator",
            message="Riwayat memuat tanda bahaya. Rekomendasi dihentikan.",
            safety_assessment={
                "status": "tanda_bahaya_darurat",
                "urgency": "darurat",
                "requires_review": True,
                "emergency_alert": True,
                "affected_foods": emergency,
                "message": "Ada catatan tanda bahaya dalam riwayat.",
                "recommended_action": EMERGENCY_ACTION,
            },
        )
    elif not age["can_continue"]:
        context.update(
            recommendation_status="ditahan_oleh_rule_engine",
            message=age["message"],
        )
    return context, records, history


@app.post("/baby-profiles/{baby_id}/precautions", status_code=201)
def add_precaution(baby_id: int, request: PrecautionCreate, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    require_baby_owner(db, baby_id, current_user.user_id)
    if not db.get(FoodItem, request.food_id):
        raise HTTPException(404, "Bahan pangan tidak ditemukan.")
    if request.trigger_id is not None:
        if request.kind != "doctor_review" or request.trigger_id == request.food_id:
            raise HTTPException(422, "Pilih bahan asal yang berbeda untuk arahan peninjauan dokter.")
        if not db.get(FoodItem, request.trigger_id):
            raise HTTPException(404, "Bahan asal tidak ditemukan.")
        history = get_baby_food_history(db, baby_id)
        if (request.trigger_id not in load_precautions(db, baby_id)
                and history.get(request.trigger_id, {}).get("status") != "perlu_ditinjau"):
            raise HTTPException(422, "Catat dahulu dugaan pemicu atau arahan dokter untuk bahan asal.")
    db.add(FoodPrecaution(baby_id=baby_id, **request.model_dump()))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Sudah ada catatan untuk bahan ini. Periksa catatan yang tersimpan.")
    return load_precautions(db, baby_id)[request.food_id]


@app.delete("/baby-profiles/{baby_id}/precautions/{food_id}", status_code=204)
def correct_precaution(baby_id: int, food_id: int, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    require_baby_owner(db, baby_id, current_user.user_id)
    row = db.get(FoodPrecaution, (baby_id, food_id))
    if not row:
        raise HTTPException(404, "Catatan pembatasan tidak ditemukan.")
    db.delete(row)
    db.commit()


@app.post("/recommendations/assess")
def assess_candidate(request: ServingCheck, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    baby = require_baby_owner(db, request.baby_id, current_user.user_id)
    context, _, history = profile_context(db, baby)
    food = db.get(FoodItem, request.food_id)
    if not food:
        raise HTTPException(404, "Bahan pangan tidak ditemukan.")
    precautions = {} if context.get("safety_assessment") else load_precautions(db, request.baby_id)
    result = assess_serving(context, history, precautions, food, request)
    if result["recommendation_eligibility"] == "PASS":
        if db.query(FoodItem).filter(func.lower(func.trim(FoodItem.name)) == food.name.lower()).count() != 1:
            raise HTTPException(503, "Identitas bahan di katalog tidak unik. Pemeriksaan ditahan.")
        result["nutrition_references"] = nutrition_references(food, history, precautions)
    return result


@app.get("/recommendations/search")
def search_recommendation_candidates(
    baby_id: int,
    q: str = "",
    top_n: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    browse: bool = False,
):
    if not 1 <= top_n <= 22:
        raise HTTPException(400, "top_n harus 1 sampai 22.")
    baby = require_baby_owner(db, baby_id, current_user.user_id)
    context, records, history = profile_context(db, baby)
    result = {
        **context, "query": q.strip(), "candidates": [], "recorded_foods": [],
        "total_candidates": 0, "total_recommended": 0, "total_not_recommended": 0,
        "total_similarity_warning": 0,
    }
    if "recommendation_status" in context:
        return result

    precautions = load_precautions(db, baby_id)
    result.update(
        precautions=list(precautions.values()), sources=SOURCES,
        triggers=list(triggers_for_review(history, precautions).values()),
    )
    query = q.strip()
    if not query and not history:
        browse = True
    matches = {
        row["food_name"].casefold() for row in food_search_engine.search(query, top_n=22)
    } if query else set()
    for record in records:
        name = record["food_name"].casefold()
        if query and name not in matches and query.casefold() not in name:
            continue
        decision = history_decision(record)
        if record["food_id"] in precautions:
            decision.update(requires_review=True, recommended_action=precautions[record["food_id"]]["message"])
        summary = {
            key: decision[key] for key in (
                "food_id", "food_name", "status", "message", "requires_review", "recommended_action"
            )
        }
        statuses = record["response_statuses"]
        summary["category"] = CATEGORY_MAPPING.get(record["food_name"])
        summary["observations"] = {
            "introductions": record["introduction_count"],
            "missing": record["introductions_without_response"],
            "no_reaction": statuses.count("tercatat_tanpa_reaksi"),
            "review": statuses.count("perlu_ditinjau"),
            "unclear": statuses.count("respons_belum_jelas"),
        }
        summary["protein_reference"] = protein_reference(record["food_name"], record.get("ingredients"))
        result["recorded_foods"].append(summary)

    # Agregasi yang sama untuk pemeriksaan darurat, riwayat, dan pemeringkatan.
    try:
        candidates = recommend_personalized(
            db, baby_id, query, top_n, history=history, precautions=precautions,
            browse_month=context["age_assessment"]["age_months"] if browse else None,
        )
    except CatalogUnavailable:
        result.update(
            recommendation_status="katalog_tidak_tersedia",
            message="Katalog pangan belum tersedia atau memiliki data ganda. Hubungi pengelola.",
        )
        return result

    if not candidates:
        message = "Tidak ada bahan baru yang cocok."
    elif browse and not query:
        message = (
            "Satu contoh per kelompok, bergilir tiap bulan untuk variasi belajar. "
            "Bahan lain tetap bisa dicari. Rotasi ini tidak menentukan kapan suatu bahan boleh diberikan."
        )
    elif query:
        message = "Hasil berdasarkan kecocokan nama atau kelompok pangan dengan kata kunci."
    else:
        message = "Bahan baru dari katalog diurutkan menurut nama."
    result.update(
        candidates=candidates,
        total_candidates=len(candidates),
        total_not_recommended=len(candidates),
        recommendation_status="perlu_pemeriksaan_lanjutan" if candidates else "belum_ada_kandidat",
        message=message,
    )
    return result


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

    if profile.birth_date > date.today():
        raise HTTPException(422, "Tanggal lahir tidak boleh di masa depan.")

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

    if not baby.birth_date or not baby.birth_date <= introduction.introduction_date <= date.today():
        raise HTTPException(422, "Tanggal pengenalan harus antara tanggal lahir dan hari ini.")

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
    response_model=FoodResponseOutput,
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

    assessment = classify_food_response_detail(new_response)
    emergency = assessment["status"] == "tanda_bahaya_darurat"
    return FoodResponseOutput.model_validate(new_response).model_copy(update={
        "observed_response_status": assessment["status"],
        "emergency_alert": emergency,
        "recommended_action": EMERGENCY_ACTION if emergency else assessment["reason"],
    })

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
    message: str = Field(min_length=1, max_length=500)
    baby_id: int
    use_gemini: bool = False


@app.post("/chat")
def chat(request: ChatRequest, db: Session = Depends(get_db),
         current_user: User = Depends(get_current_user)):
    baby = require_baby_owner(db, request.baby_id, current_user.user_id)
    if has_positive_keyword(" ".join(request.message.split()), EMERGENCY_KEYWORDS):
        return {"reply": EMERGENCY_ACTION, "emergency_alert": True}
    context, records, _ = profile_context(db, baby)
    if context.get("safety_assessment"):
        return {"reply": EMERGENCY_ACTION, "emergency_alert": True}
    if not context["age_assessment"]["can_continue"]:
        return {"reply": context["message"]}
    if load_precautions(db, baby.baby_id) or any(history_decision(row)["requires_review"] for row in records):
        general = education_reply(request.message, context["age_assessment"]["guidance"])
        warning = "Ada catatan yang perlu ditinjau. Ikuti arahan dokter untuk pangan terkait dan jangan mencoba ulang sendiri."
        if general.get("mode") == "safety":
            return {"reply": warning, "mode": "safety"}
        return {**general, "reply": general["reply"] + "\n\n" + warning, "mode": "safety"}

    return education_reply(
        request.message, context["age_assessment"]["guidance"], request.use_gemini
    )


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
        FoodResponse.recorded_at.desc()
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
                    "recorded_at": (
                        response.recorded_at.isoformat()
                        if response.recorded_at else None
                    )
                })

                total_responses += 1

                if response.review_status == "belum_ditinjau":
                    total_pending += 1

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
            "pending_reviews": total_pending
        },

        "babies": baby_details,

        "note": (
            "Seluruh respons merupakan pengamatan pengasuh. "
            "Data tidak dapat digunakan sebagai diagnosis alergi."
        )
    }
