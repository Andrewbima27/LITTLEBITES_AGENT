from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from app.search_engine import food_search_engine
from app.rule_engine import (
    get_all_rules,
    get_rules_by_status,
    get_rule_readiness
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
    BabyProfileCreate,
    BabyProfileResponse,
    FoodIntroductionCreate,
    FoodIntroductionResponse,
    FoodResponseCreate,
    FoodResponseOutput
)
from app.security import hash_password
from fastapi.middleware.cors import CORSMiddleware
from app.safety_validator import (
    check_food_safety,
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
):
    if top_n < 1 or top_n > 22:
        raise HTTPException(
            status_code=400,
            detail="top_n harus 1 sampai 22.",
        )

    if not q.strip():
        # Query kosong diperbolehkan jika bayi
        # sudah memiliki riwayat tanpa reaksi.
        history = get_baby_food_history(
            db=db,
            baby_id=baby_id,
        )

        has_tolerated_history = any(
            item["status"] == "tercatat_tanpa_reaksi"
            for item in history.values()
        )

        if not has_tolerated_history:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Masukkan kata kunci atau catat "
                    "riwayat makanan tanpa reaksi "
                    "terlebih dahulu."
                ),
            )

    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

    if baby is None:
        raise HTTPException(
            status_code=404,
            detail="Profil bayi tidak ditemukan.",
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

        candidate["safety_status"] = safety["status"]
        candidate["safety_message"] = safety["message"]

        # Status ini hanya menunjukkan pemeriksaan riwayat.
        # Belum menggantikan aturan usia, tekstur, atau penyajian.
        candidate["eligible_for_recommendation"] = (
            safety["status"] in {
                "belum_ada_riwayat",
                "tercatat_tanpa_reaksi",
            }
        )

        food = db.query(FoodItem).filter(
            FoodItem.food_id == candidate["food_id"]
        ).first()

        candidate["category"] = (
            food.food_group
            if food and food.food_group
            else "Kategori belum tersedia"
        )

    has_personalized_candidate = any(
        item["personalization_status"] in {
            "dipersonalisasi_berdasarkan_riwayat",
            "dipersonalisasi_berdasarkan_komposisi",
        }
        for item in candidates
    )

    has_history_filter = any(
        item["personalization_status"]
        == "riwayat_digunakan_sebagai_filter"
        for item in candidates
    )

    if has_personalized_candidate:
        recommendation_status = (
            "kandidat_berhasil_dipersonalisasi"
        )
    elif has_history_filter:
        recommendation_status = (
            "kandidat_ditemukan_dengan_filter_riwayat"
        )
    elif candidates:
        recommendation_status = (
            "kandidat_ditemukan_belum_personal"
        )
    else:
        recommendation_status = "belum_ada_kandidat"

    return {
        "baby_id": baby_id,
        "query": q,
        "total_candidates": len(candidates),
        "candidates": candidates,
        "recommendation_status": recommendation_status,
        "message": (
            "Kandidat diurutkan berdasarkan "
            "kemiripan komposisi gizi menggunakan "
            "Cosine Similarity dan riwayat pangan. "
            "Skor bukan probabilitas keamanan "
            "atau diagnosis alergi."
        ),
    }

@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password)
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
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.user_id == profile.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Akun orang tua tidak ditemukan."
        )

    new_profile = BabyProfile(
        user_id=profile.user_id,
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
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.user_id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Akun orang tua tidak ditemukan."
        )

    return db.query(BabyProfile).filter(
        BabyProfile.user_id == user_id
    ).all()

@app.post(
    "/food-introductions",
    response_model=FoodIntroductionResponse,
    status_code=201
)
def create_food_introduction(
    introduction: FoodIntroductionCreate,
    db: Session = Depends(get_db)
):
    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == introduction.baby_id
    ).first()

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
    db: Session = Depends(get_db)
):
    baby = db.query(BabyProfile).filter(
        BabyProfile.baby_id == baby_id
    ).first()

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
    db: Session = Depends(get_db)
):
    introduction = db.query(FoodIntroduction).filter(
        FoodIntroduction.introduction_id == response.introduction_id
    ).first()

    if introduction is None:
        raise HTTPException(
            status_code=404,
            detail="Catatan pengenalan pangan tidak ditemukan."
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
):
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
):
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
