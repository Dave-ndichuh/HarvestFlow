from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ariadne import make_executable_schema, load_schema_from_path
from ariadne.asgi import GraphQL
from app.database import init_db
from app.resolvers import resolvers
from app.auth import create_access_token
from contextlib import asynccontextmanager
from pydantic import BaseModel

# Define Resolvers
type_defs = load_schema_from_path("schema.graphql")

schema = make_executable_schema(type_defs, resolvers)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DB
    print("Initializing Database...")
    try:
        init_db()
        print("Database Connected Successfully.")
    except Exception as e:
        print(f"Database Connection Failed: {e}")
    yield
    # Shutdown logic if needed

app = FastAPI(title="HarvestFlow Core API", version="1.0.0", lifespan=lifespan)

# CORS for Mobile App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to app scheme / domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auth Models
class UserLogin(BaseModel):
    username: str
    password: str

@app.post("/token")
async def login(user: UserLogin):
    # Mock user validation (Replace with DB lookup in production)
    if user.username == "demo@harvestflow.ai" and user.password == "password":
        access_token = create_access_token(data={"sub": user.username})
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(status_code=400, detail="Incorrect username or password")

@app.get("/")
def read_root():
    return {"message": "Welcome to HarvestFlow AI Core API. Visit /graphql for the playground."}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "core-api"}

app.mount("/graphql", GraphQL(schema, debug=True))
