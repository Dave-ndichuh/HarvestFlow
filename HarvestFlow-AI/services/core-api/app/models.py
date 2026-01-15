from typing import Optional, List
from datetime import datetime
from uuid import UUID, uuid4
from sqlmodel import SQLModel, Field, Relationship
from geoalchemy2 import Geometry
from sqlalchemy import Column, text
from enum import Enum

# Enums
class PlanTier(str, Enum):
    FREE = "FREE"
    PRO = "PRO"
    ENTERPRISE = "ENTERPRISE"

class UserRole(str, Enum):
    OWNER = "OWNER"
    AGRONOMIST = "AGRONOMIST"
    OPERATOR = "OPERATOR"

class RecommendationType(str, Enum):
    IRRIGATE = "IRRIGATE"
    FERTILIZE = "FERTILIZE"
    HARVEST = "HARVEST"
    PEST_CONTROL = "PEST_CONTROL"

class RecommendationStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    EXECUTED = "EXECUTED"

# Models

class Tenant(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str
    plan_tier: PlanTier = Field(default=PlanTier.FREE)
    carbon_tracking_enabled: bool = Field(default=False)
    
    users: List["User"] = Relationship(back_populates="tenant")
    fields_list: List["FieldModel"] = Relationship(back_populates="tenant")

class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    tenant_id: UUID = Field(foreign_key="tenant.id")
    email: str = Field(unique=True, index=True)
    full_name: str
    role: UserRole = Field(default=UserRole.OWNER)
    hashed_password: str

    tenant: Tenant = Relationship(back_populates="users")

class FieldModel(SQLModel, table=True):
    __tablename__ = "fields"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    tenant_id: UUID = Field(foreign_key="tenant.id")
    name: str
    crop_type: str
    planting_date: datetime
    
    # GeoSpatial Column (Polygon)
    boundary: Any = Field(sa_column=Column(Geometry("POLYGON"))) 
    
    tenant: Tenant = Relationship(back_populates="fields_list")
    active_recommendations: List["Recommendation"] = Relationship(back_populates="field")

class SensorReading(SQLModel, table=True):
    # Time-series hypertable candidate
    time: datetime = Field(primary_key=True)
    sensor_id: UUID = Field(primary_key=True)
    field_id: UUID = Field(foreign_key="fields.id")
    soil_moisture: float
    temperature: float
    nitrogen_level: float

class Recommendation(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    field_id: UUID = Field(foreign_key="fields.id")
    type: RecommendationType
    status: RecommendationStatus = Field(default=RecommendationStatus.PENDING)
    generated_reasoning: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    field: FieldModel = Relationship(back_populates="active_recommendations")

class VectorStore(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    content: str
    metadata_json: str = Field(default="{}") # Store source, page number etc.
    embedding: Any = Field(sa_column=Column(Vector(1536))) # OpenAI dimension

# Fix for type hint forward reference
from typing import Any
from pgvector.sqlalchemy import Vector
