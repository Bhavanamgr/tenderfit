from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.routers import analysis, auth, dashboard, profile, question, tender

app = FastAPI(title="TenderFit API")
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(tender.router)
app.include_router(analysis.router)
app.include_router(question.router)
app.include_router(dashboard.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db")
def database_health_check(db: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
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
