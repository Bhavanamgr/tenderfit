from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.rate_limit import account_limiter, ip_limiter
from app.core.security import create_access_token, refresh_access_token
from app.dependencies import CurrentUser, Database, oauth2_scheme
from app.models import User
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth import (
    EmailAlreadyRegisteredError,
    authenticate_user,
    normalise_email,
    register_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Database) -> User:
    try:
        return register_user(db, data)
    except EmailAlreadyRegisteredError as error:
        raise HTTPException(status_code=409, detail="Email is already registered") from error


TOO_MANY_ATTEMPTS = HTTPException(
    status_code=429,
    detail="Too many failed attempts. Please try again in 15 minutes.",
)


@router.post("/login")
def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Database,
) -> Token:
    # Behind a proxy, run uvicorn with --proxy-headers so this is the visitor's address.
    ip_address = request.client.host if request.client else "unknown"
    account_key = f"{normalise_email(form.username)}|{ip_address}"

    if not account_limiter.start_attempt(account_key):
        raise TOO_MANY_ATTEMPTS
    if not ip_limiter.start_attempt(ip_address):
        account_limiter.cancel_attempt(account_key)
        raise TOO_MANY_ATTEMPTS

    user = authenticate_user(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # A successful login doesn't count as a failure.
    account_limiter.reset(account_key)
    ip_limiter.cancel_attempt(ip_address)
    return Token(access_token=create_access_token(user.id))


@router.post("/refresh")
def refresh(token: Annotated[str, Depends(oauth2_scheme)], _user: CurrentUser) -> Token:
    # CurrentUser has already checked the token and that the account still exists.
    new_token = refresh_access_token(token)
    if new_token is None:
        raise HTTPException(
            status_code=401,
            detail="Your session has ended. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=new_token)


@router.get("/me", response_model=UserRead)
def read_me(current_user: CurrentUser) -> User:
    return current_user
