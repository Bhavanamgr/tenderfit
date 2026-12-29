from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.rate_limit import login_limiter
from app.core.security import create_access_token
from app.database.session import get_db
from app.dependencies import CurrentUser
from app.models import User
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth import EmailAlreadyRegisteredError, authenticate_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Annotated[Session, Depends(get_db)]) -> User:
    try:
        return register_user(db, data)
    except EmailAlreadyRegisteredError as error:
        raise HTTPException(status_code=409, detail="Email is already registered") from error


@router.post("/login")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> Token:
    email = form.username.strip().lower()
    if login_limiter.is_blocked(email):
        raise HTTPException(
            status_code=429,
            detail="Too many failed attempts. Please try again in 15 minutes.",
        )

    user = authenticate_user(db, form.username, form.password)
    if user is None:
        login_limiter.record_failure(email)
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    login_limiter.reset(email)
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserRead)
def read_me(current_user: CurrentUser) -> User:
    return current_user
