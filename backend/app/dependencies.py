from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.rate_limit import ai_limiter
from app.core.security import read_access_token
from app.database.session import get_db
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
Database = Annotated[Session, Depends(get_db)]


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Database,
) -> User:
    user_id = read_access_token(token)
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def use_ai_request(current_user: CurrentUser) -> None:
    if not ai_limiter.take(current_user.id):
        raise HTTPException(
            status_code=429,
            detail=f"You have used today's {ai_limiter.limit_per_day} AI requests. Please try again tomorrow.",
        )


# Add to an endpoint that calls Gemini. Put it after the tender parameter, so a
# request for someone else's tender fails with 404 before it uses the allowance.
AiRequest = Annotated[None, Depends(use_ai_request)]
