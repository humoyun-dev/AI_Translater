from fastapi import FastAPI
from .routers import auth
from .db.session import engine, Base

app = FastAPI(title="AI_Translater API", version="0.1.0")


@app.get("/health", tags=["system"]) 
async def health():
    return {"status": "ok"}


app.include_router(auth.router, prefix="/auth", tags=["auth"])


@app.on_event("startup")
async def on_startup():
    # Auto-create tables at startup for development/demo
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
