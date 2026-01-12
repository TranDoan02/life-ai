from fastapi import FastAPI
from app.api import runs
from app.core.database import engine, Base

app = FastAPI(
    title="Molecule Design Pipeline",
    description="Agentic molecule generation and screening pipeline",
    version="1.0.0"
)

# Include routers
app.include_router(runs.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Molecule Design Pipeline API",
        "status": "running"
    }


@app.on_event("startup")
async def startup():
    """Create database tables on startup"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    await engine.dispose()
