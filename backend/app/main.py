from fastapi import FastAPI, HTTPException, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.dependencies import Database
from app.routers import analysis, auth, dashboard, profile, question, tender

app = FastAPI(title="TenderFit API")
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(tender.router)
app.include_router(analysis.router)
app.include_router(question.router)
app.include_router(dashboard.router)

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    return response


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db")
def database_health_check(db: Database) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail="Database is not available") from error
    return {"database": "ok"}


@app.get("/about")
def about() -> dict[str, str]:
    return {
        "name": "TenderFit",
        "description": "Helps businesses check if they are eligible for a government tender.",
    }
