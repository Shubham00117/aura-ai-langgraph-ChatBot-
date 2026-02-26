from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import router

# Initialize FastAPI
app = FastAPI(title="Aura AI - API")

# Setup CORS for the Streamlit UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Attach routes
app.include_router(router, prefix="/api")

@app.get("/")
def health_check():
    """Simple health check endpoint."""
    return {"status": "online", "model": "Aura AI Backend"}
