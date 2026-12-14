from typing import Literal

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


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
    observed_response_status: str | None = None
    emergency_alert: bool | None = None
    recommended_action: str | None = None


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


class PrecautionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    food_id: int = Field(gt=0)
    kind: Literal["suspected", "doctor_avoid_all_forms", "doctor_review"]
    trigger_id: int | None = Field(default=None, gt=0)


class TriggerCheck(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    trigger_id: int = Field(gt=0)
    assessment: Literal["distinct", "clinician_guidance", "uncertain"]


class ServingCheck(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    baby_id: int = Field(gt=0)
    food_id: int = Field(gt=0)
    ingredient_ids: list[int] | None = Field(default=None, max_length=22)
    first_exposure: bool | None = None
    ready: bool | None = None
    allergy_clear: bool | None = None
    trigger_checks: list[TriggerCheck] = Field(default_factory=list, max_length=22)
    texture: bool | None = None
    choking: bool | None = None
    prepared: bool | None = None
    hygiene: bool | None = None
    supervised: bool | None = None
