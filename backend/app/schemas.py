
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field
from app.rule_engine import assess_profile_age
from app.safety_validator import classify_food_response


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    name: str
    email: EmailStr
    role: str

class BabyProfileCreate(BaseModel):
    nickname: str = Field(min_length=1, max_length=100)
    birth_date: date


class BabyProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    baby_id: int
    user_id: int
    nickname: str
    birth_date: date


    @computed_field
    @property
    def mpasi_age(self) -> dict:
        assessment = assess_profile_age(self.birth_date)
        return {key: assessment[key] for key in ("months", "can_continue", "message")}


class FoodIntroductionCreate(BaseModel):
    baby_id: int
    food_id: int
    introduction_date: date
    notes: str | None = None


class FoodResponseCreate(BaseModel):
    introduction_id: int

    observed_response: str = Field(min_length=1, max_length=150)
    caregiver_notes: str | None = None

    # Data pengamatan terstruktur
    symptom_category: str | None = Field(default=None, max_length=100)
    onset_minutes: int | None = Field(default=None, ge=0)
    severity: str | None = Field(default=None, max_length=50)
    action_taken: str | None = None


class FoodResponseOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    response_id: int
    introduction_id: int

    observed_response: str
    caregiver_notes: str | None = None

    symptom_category: str | None = None
    onset_minutes: int | None = None
    severity: str | None = None
    action_taken: str | None = None
    review_status: str

    recorded_at: datetime

    @computed_field
    @property
    def observation_status(self) -> str:
        return classify_food_response(self)


class SavedFoodResponse(FoodResponseOutput):
    @computed_field
    @property
    def emergency_alert(self) -> bool:
        return self.observation_status == "tanda_bahaya_darurat"


class FoodIntroductionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    introduction_id: int
    baby_id: int
    food_id: int
    introduction_date: date
    notes: str | None = None
    responses: list[FoodResponseOutput] = Field(default_factory=list)

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: str
    role: str
