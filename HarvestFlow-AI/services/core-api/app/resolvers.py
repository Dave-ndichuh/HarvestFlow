from ariadne import QueryType, MutationType, ObjectType, convert_kwargs_to_snake_case
from sqlmodel import select, Session
from app.models import User, FieldModel, Recommendation, SensorReading, Tenant, UserRole, VectorStore
from app.database import engine
from datetime import datetime
from uuid import uuid4

query = QueryType()
mutation = MutationType()
field_type = ObjectType("Field")

# --- Helpers ---
def get_session():
    return Session(engine)

# --- Queries ---

@query.field("health")
def resolve_health(*_):
    return "Healthy"

@query.field("me")
def resolve_me(_, info):
    # Mock Auth for MVP: Return the first user or a dummy one
    with get_session() as session:
        statement = select(User).limit(1)
        user = session.exec(statement).first()
        if not user:
            # Create a default seed user/tenant if none exists
            tenant = Tenant(name="Demo Farm", plan_tier="PRO")
            session.add(tenant)
            session.commit()
            
            user = User(
                tenant_id=tenant.id, 
                email="farmer@harvestflow.ai", 
                full_name="John Doe", 
                role=UserRole.OWNER, 
                hashed_password="hashed_secret"
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        return user

@query.field("myFields")
def resolve_my_fields(_, info):
    with get_session() as session:
        # In real app, filter by info.context.user.tenant_id
        statement = select(FieldModel)
        results = session.exec(statement).all()
        return results

@query.field("field")
def resolve_field(_, info, id):
    with get_session() as session:
        return session.get(FieldModel, id)

@query.field("askAgronomist")
def resolve_ask_agronomist(_, info, query):
    with get_session() as session:
        # 1. Check if we have any knowledge base; if not, seed it (Mocking ingestion)
        existing = session.exec(select(VectorStore)).first()
        if not existing:
            # Seed a dummy manual
            dummy_manual = VectorStore(
                content="Corn interactions: When soil moisture drops below 30% during flowering, yield decreases by 15%. Recommended action: Irrigate immediately.",
                embedding=[0.1] * 1536 # Mock embedding
            )
            session.add(dummy_manual)
            session.commit()
        
        # 2. Perform Vector Search (Mock implementation for MVP without real embeddings)
        # In prod: embedding = openai.Embedding.create(input=query)
        # statement = select(VectorStore).order_by(VectorStore.embedding.cosine_distance(embedding)).limit(1)
        
        # For MVP, just fetch the seeded manual to demonstrate the flow
        result = session.exec(select(VectorStore)).first()
        context = result.content if result else "No data."
        
        return {
            "answer": f"analyzing '{query}'... Found relevant context: '{context}'. Recommendation: Monitor moisture levels closely.",
            "sqlGenerated": "SELECT avg(soil_moisture) FROM sensor_readings WHERE field_id = '...' AND time > NOW() - INTERVAL '7 days'",
            "suggestedActions": ["Inspect Field 2", "Calibrate Moisture Sensor", "Schedule Irrigation"]
        }

# --- Mutations ---

@mutation.field("createField")
@convert_kwargs_to_snake_case
def resolve_create_field(_, info, name, crop_type, planting_date, boundary_wkt):
    with get_session() as session:
        # Mock tenant ID 
        tenant = session.exec(select(Tenant)).first()
        
        # Parse date
        p_date = datetime.fromisoformat(planting_date.replace("Z", "+00:00"))
        
        new_field = FieldModel(
            tenant_id=tenant.id,
            name=name,
            crop_type=crop_type,
            planting_date=p_date,
            boundary=boundary_wkt # In real PostGIS, use ST_GeomFromText
        )
        session.add(new_field)
        session.commit()
        session.refresh(new_field)
        return new_field

@mutation.field("recordSensorReading")
def resolve_record_sensor(_, info, fieldId, sensorId, moisture, temp, nitrogen):
    with get_session() as session:
        reading = SensorReading(
            time=datetime.utcnow(),
            sensor_id=sensorId,
            field_id=fieldId,
            soil_moisture=moisture,
            temperature=temp,
            nitrogen_level=nitrogen
        )
        session.add(reading)
        session.commit()
        return True

@mutation.field("approveRecommendation")
def resolve_approve_rec(_, info, id):
    with get_session() as session:
        rec = session.get(Recommendation, id)
        if rec:
            rec.status = "APPROVED"
            session.add(rec)
            session.commit()
            return True
        return False

# --- Field Type Resolvers ---

@field_type.field("activeRecommendations")
def resolve_field_recs(obj, info):
    # obj is FieldModel instance
    with get_session() as session:
        # re-attach to session if detached or simple lazy load
        # For simplicity, assuming eager load or new query
        stmt = select(Recommendation).where(Recommendation.field_id == obj.id)
        return session.exec(stmt).all()

resolvers = [query, mutation, field_type]
