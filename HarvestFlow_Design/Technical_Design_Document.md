# Technical Design Document: HarvestFlow AI
**Version:** 1.0.0
**Date:** 2026-01-08
**Author:** CTO & Chief Systems Architect

## 1. Executive Summary
HarvestFlow AI is a next-generation AgTech platform designed for the 2026 agricultural landscape. It creates a "Predictive, Autonomous, and Interconnected Farming" ecosystem. Moving beyond descriptive analytics, it uses Generative AI, Edge IoT fusion, and autonomous actuation to prescribe and execute farming actions. The system is built to be offline-first, scalable, and multi-tenant.

---

## 2. High-Level System Architecture

### 2.1 Core Principles
1.  **Offline-First:** Mobile clients synchronize via WatermelonDB (local SQLite) and GraphQL.
2.  **Event-Driven:** IoT sensors and satellite feeds trigger ingestion pipelines via Kafka/PubSub.
3.  **Composable:** Microservices architecture for Scalability (AI, IoT, Core, FinTech).
4.  **AI-Native:** RAG pipelines integrated deeply into the user experience.

### 2.2 Architecture Diagram

```mermaid
graph TD
    subgraph "Edge / Field Layer"
        Mobile[Mobile App (React Native)] -->|GraphQL/Sync| EdgeGateway[Edge API Gateway]
        Sensors[LoRaWAN Sensors] -->|MQTT| IoTGateway[IoT Gateway / Greengrass]
        Tractors[Autonomous Machinery] <-->|ISOXML| ActionEngine[Action Engine]
    end

    subgraph "Cloud Infrastructure (AWS/GCP)"
        EdgeGateway --> API_LB[Load Balancer]
        IoTGateway --> PubSub[Message Queue / Kafka]
        
        subgraph "Backend Services"
            Auth[Auth Service (OAuth2/OIDC)]
            CoreAPI[Core API Service (FastAPI + GraphQL)]
            Ingest[Data Ingestion Service]
            Agronomist[AI/RAG Service (Python)]
        end

        API_LB --> CoreAPI
        PubSub --> Ingest
        CoreAPI <--> Agronomist
        Ingest --> DB_Rough

        subgraph "Data Layer"
            Postgres[(PostgreSQL - Relational)]
            PostGIS[(PostGIS - Spatial)]
            Timescale[(TimescaleDB - Time-Series)]
            VectorDB[(Vector DB - RAG Embeddings)]
        end

        CoreAPI --> Postgres
        CoreAPI --> PostGIS
        Ingest --> Timescale
        Agronomist --> VectorDB
        Agronomist --> Postgres
    end

    subgraph "External Integrations"
        Sentinel[Sentinel-2 Satellite API] --> Ingest
        VertexAI[Google Vertex AI / Gemini] <--> Agronomist
    end
```

### 2.3 Data Flow: From Sensor to Screen

```mermaid
sequenceDiagram
    participant Sensor as Field Sensor (Moisture)
    participant IoT as IoT Gateway
    participant Cloud as Cloud Ingestion
    participant DB as TimescaleDB
    participant AI as AI Engine (Vertex)
    participant API as GraphQL API
    participant Mobile as Farmer's App

    Sensor->>IoT: Emits Moisture Level (MQTT)
    IoT->>Cloud: Forwards Payload
    Cloud->>DB: Winters Data (Time-series)
    
    par Real-time Analysis
        Cloud->>AI: Trigger Anomaly Check
        AI->>AI: Detect "Low Moisture Risk"
        AI->>DB: Store Alert/Recommendation
    end

    Mobile->>API: Background Sync (Pull)
    API->>DB: Fetch New Alerts
    API->>Mobile: JSON Payload (New Alerts)
    Mobile->>Mobile: Store in SQLite (Offline)
    Mobile-->>Farmer: Push Notification: "Field 4 needs water."
```

---

## 3. Directory Structure (Monorepo)

A scalable Nx-style or Turborepo structure to house all services, ensuring shared types and utilities.

```
HarvestFlow-AI/
├── apps/
│   ├── mobile-app/              # React Native (Offline-first)
│   ├── web-dashboard/           # React Admin Panel (Enterprise)
│   └── docs/                    # Documentation Site
├── services/
│   ├── core-api/                # FastAPI + Ariadne (GraphQL)
│   │   ├── app/
│   │   │   ├── models/          # SQLModel/Pydantic
│   │   │   ├── resolvers/       # GraphQL Resolvers
│   │   │   └── services/        # Business Logic
│   ├── ai-agronomist/           # RAG Service & LLM Agents
│   ├── iot-ingest/              # Go/Rust High-throughput Consumer
│   └── action-engine/           # ISOXML Generator for Tractors
├── packages/
│   ├── common/                  # Shared Pydantic Models / Utils
│   ├── db-schema/               # Prisma/Alembic Migrations
│   ├── ui-kit/                  # Shared React Native/Web Components
│   └── eslint-config/           # Linting Rules
├── docker/
│   ├── dev/
│   └── prod/
├── infra/                       # Terraform / K8s Manifests
├── .github/                     # CI/CD Workflows
└── docker-compose.yml           # Local Dev Environment
```

---

## 4. Database Schema Strategy

We utilize a hybrid database strategy:
*   **Users & Business Logic:** PostgreSQL (Tenants, Farms, Crops).
*   **Geospatial:** PostGIS (Field Boundaries, Zones).
*   **Sensor Data:** TimescaleDB (hypertable for sensors).
*   **Knowledge Base:** pgvector (Embeddings for RAG).

### 4.1 SQL Schema (Pseudo-code)

```sql
-- MULTI-TENANCY: All core tables have tenant_id

-- TENANTS (SaaS Strategy)
CREATE TABLE tenants (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    plan_tier ENUM('FREE', 'PRO', 'ENTERPRISE'),
    carbon_tracking_enabled BOOLEAN DEFAULT FALSE
);

-- USERS
CREATE TABLE users (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    email VARCHAR(255) UNIQUE,
    role ENUM('OWNER', 'AGRONOMIST', 'OPERATOR')
);

-- FIELDS (Spatial)
CREATE TABLE fields (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100),
    boundary GEOMETRY(POLYGON, 4326), -- PostGIS
    crop_type VARCHAR(50),
    planting_date DATE
);

-- SENSORS (Time-Series)
CREATE TABLE sensor_readings (
    time TIMESTAMPTZ NOT NULL,
    sensor_id UUID,
    field_id UUID,
    soil_moisture DOUBLE PRECISION,
    temperature DOUBLE PRECISION,
    nitrogen_level DOUBLE PRECISION
);
-- Convert to hypertable via TimescaleDB
SELECT create_hypertable('sensor_readings', 'time');

-- AI RECOMMENDATIONS
CREATE TABLE recommendations (
    id UUID PRIMARY KEY,
    field_id UUID REFERENCES fields(id),
    type ENUM('IRRIGATE', 'FERTILIZE', 'HARVEST'),
    status ENUM('PENDING', 'APPROVED', 'EXECUTED'),
    generated_reasoning TEXT, -- LLM explanation
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 5. GraphQL API Definition

We use GraphQL to prevent over-fetching, crucial for low-bandwidth satellite connections.

```graphql
scalar DateTime
scalar JSON
scalar GeoJSON

type Query {
    # Viewer Context
    me: User!
    
    # Farming Data
    myFields: [Field!]!
    field(id: ID!): Field
    
    # Agronomist Chat
    askAgronomist(query: String!, context: AgronomistContextInput): AgronomistResponse!
}

type Mutation {
    # Farm Management
    createField(input: CreateFieldInput!): Field!
    
    # Sensor Actions
    triggerSensorCalibration(sensorId: ID!): Boolean
    
    # Recommendations
    approveRecommendation(id: ID!): ActionPlan! # Returns machine instructions
}

type Field {
    id: ID!
    name: String!
    boundary: GeoJSON!
    currentHealthScore: Float
    
    # Resolvers fetch this from TimescaleDB
    recentSensors(limit: Int = 10): [SensorReading!]! 
    
    # Fetched from AI Service
    activeRecommendations: [Recommendation!]!
}

type AgronomistResponse {
    answer: String!      # Natural language answer
    dataSources: [String!] # Citations
    suggestedActions: [Recommendation!]
    sqlGenerated: String # Debug info for the CTO
}
```

---

## 6. The "Conversational Agronomist" (RAG Pipeline)

The core USP. It translates natural language -> SQL/Vector Search -> Synthesis.

### Logic Flow (Python Pseudo-code)

```python
class ConversationalAgronomist:
    def __init__(self, user, llm_client, vector_db, sql_db):
        self.user = user
        self.llm = llm_client # e.g., Gemini Pro
    
    async def process_query(self, query_text: str):
        # Step 1: Intent Classification
        intent = await self.llm.classify(query_text, ["DATA_RETRIEVAL", "ADVICE", "ACTION"])
        
        context_data = ""
        
        if intent == "DATA_RETRIEVAL":
            # Step 2a: Text-to-SQL
            # "How is the nitrogen in Field 4?" -> "SELECT nitrogen... FROM sensors..."
            sql_query = await self.llm.generate_sql(query_text, schema=self.sql_db.schema)
            context_data = await self.sql_db.execute(sql_query)
            
        elif intent == "ADVICE":
            # Step 2b: Vector Search (RAG)
            # "How do I treat blight?" -> Retrieve from manual
            docs = await self.vector_db.similarity_search(query_text)
            context_data = docs.summarize()
            
        # Step 3: Synthesis
        # Combine retrieved data with LLM generation
        answer = await self.llm.generate_response(
            prompt=f"User predicted: {query_text}. Context: {context_data}. Answer as an expert Agronomist."
        )
        
        return answer
```

---

## 7. SaaS Strategy & Multi-Tenancy

### Security Levels
1.  **Row-Level Security (RLS):** Enabled on PostgreSQL. Every query automatically appends `WHERE tenant_id = current_user.tenant_id`.
2.  **Encryption:** At rest (database) and in transit (TLS 1.3).
3.  **Role-Based Access (RBAC):**
    *   *Farm Owner*: Full write access, billing.
    *   *Agronomist*: Read/Write field data, cannot delete farm.
    *   *Operator*: Read-only tasks, Write completion status.

### Usage Limits (Tiered)
*   **Freemium:** 1 Field, 5 Sensors, Basic AI (Standard LLM).
*   **Pro:** Unlimited Fields, Advanced RAG (Gemini Ultra), Data Export.
*   **Enterprise:** Custom ISOXML Integrations, Dedicated Cluster, Carbon MRT Reporting.
