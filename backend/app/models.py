
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(
        String(20),
        nullable=False,
        default="user",
        server_default="user"
    )

    baby_profiles = relationship(
        "BabyProfile",
        back_populates="user"
    )


class BabyProfile(Base):
    __tablename__ = "baby_profiles"

    baby_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    nickname = Column(String(100), nullable=False)
    birth_date = Column(Date, nullable=False)

    user = relationship("User", back_populates="baby_profiles")
    food_introductions = relationship(
        "FoodIntroduction",
        back_populates="baby"
    )
    recommendations = relationship(
        "Recommendation",
        back_populates="baby"
    )


class FoodItem(Base):
    __tablename__ = "food_items"

    food_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    ingredients = Column(Text, nullable=True)
    food_group = Column(String(100), nullable=True)
    texture = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    food_introductions = relationship(
        "FoodIntroduction",
        back_populates="food"
    )
    recommendation_items = relationship(
        "RecommendationItem",
        back_populates="food"
    )


class FoodIntroduction(Base):
    __tablename__ = "food_introductions"

    introduction_id = Column(Integer, primary_key=True, index=True)
    baby_id = Column(Integer, ForeignKey("baby_profiles.baby_id"), nullable=False)
    food_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=False)
    introduction_date = Column(Date, nullable=False)
    notes = Column(Text, nullable=True)

    baby = relationship("BabyProfile", back_populates="food_introductions")
    food = relationship("FoodItem", back_populates="food_introductions")
    responses = relationship(
        "FoodResponse",
        back_populates="introduction",
        cascade="all, delete-orphan"
    )


class FoodResponse(Base):
    __tablename__ = "food_responses"

    response_id = Column(Integer, primary_key=True, index=True)
    introduction_id = Column(
        Integer,
        ForeignKey("food_introductions.introduction_id"),
        nullable=False
    )

    observed_response = Column(String(150), nullable=False)
    caregiver_notes = Column(Text, nullable=True)

    # Data pengamatan terstruktur
    symptom_category = Column(String(100), nullable=True)
    onset_minutes = Column(Integer, nullable=True)
    severity = Column(String(50), nullable=True)
    action_taken = Column(Text, nullable=True)
    review_status = Column(
        String(50),
        nullable=False,
        default="belum_ditinjau"
    )

    recorded_at = Column(DateTime, server_default=func.now())

    introduction = relationship(
        "FoodIntroduction",
        back_populates="responses"
    )


class KnowledgeSource(Base):
    __tablename__ = "knowledge_sources"

    source_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    publisher = Column(String(150), nullable=True)
    publication_year = Column(Integer, nullable=True)
    source_url = Column(String(500), nullable=True)

    food_rules = relationship(
        "FoodRule",
        back_populates="source"
    )


class FoodRule(Base):
    __tablename__ = "food_rules"

    rule_id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String(255), nullable=False)
    condition = Column(Text, nullable=True)
    action = Column(Text, nullable=True)
    source_id = Column(
        Integer,
        ForeignKey("knowledge_sources.source_id"),
        nullable=True
    )
    is_active = Column(Boolean, default=True, nullable=False)

    source = relationship(
        "KnowledgeSource",
        back_populates="food_rules"
    )


class Recommendation(Base):
    __tablename__ = "recommendations"

    recommendation_id = Column(Integer, primary_key=True, index=True)
    baby_id = Column(Integer, ForeignKey("baby_profiles.baby_id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    status = Column(String(50), nullable=False)
    explanation = Column(Text, nullable=True)

    baby = relationship("BabyProfile", back_populates="recommendations")
    items = relationship(
        "RecommendationItem",
        back_populates="recommendation"
    )


class RecommendationItem(Base):
    __tablename__ = "recommendation_items"

    recommendation_item_id = Column(Integer, primary_key=True, index=True)
    recommendation_id = Column(
        Integer,
        ForeignKey("recommendations.recommendation_id"),
        nullable=False
    )
    food_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=False)
    similarity_score = Column(Float, nullable=True)
    rule_status = Column(String(50), nullable=True)

    recommendation = relationship(
        "Recommendation",
        back_populates="items"
    )
    food = relationship(
        "FoodItem",
        back_populates="recommendation_items"
    )


class FoodPrecaution(Base):
    """Laporan pengasuh per anak dan bahan, terpisah dari paparan dan diagnosis terverifikasi."""
    __tablename__ = "food_precautions"

    baby_id = Column(Integer, ForeignKey("baby_profiles.baby_id"), primary_key=True)
    food_id = Column(Integer, ForeignKey("food_items.food_id"), primary_key=True)
    kind = Column(String(30), nullable=False)
    trigger_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=True)
    recorded_at = Column(DateTime, nullable=False, server_default=func.now())
    food = relationship("FoodItem", foreign_keys=[food_id], lazy="joined")
    trigger = relationship("FoodItem", foreign_keys=[trigger_id], lazy="joined")
