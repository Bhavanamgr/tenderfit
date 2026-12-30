from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import User
from app.schemas.user import UserCreate

# Checked when the email is unknown, so a wrong email takes as long as a wrong
# password and the response time doesn't reveal which emails have accounts.
DUMMY_PASSWORD_HASH = hash_password("not-a-real-password")


class EmailAlreadyRegisteredError(Exception):
    pass


def normalise_email(email: str) -> str:
    return email.strip().lower()


def register_user(db: Session, data: UserCreate) -> User:
    user = User(
        email=normalise_email(data.email),
        password_hash=hash_password(data.password.get_secret_value()),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise EmailAlreadyRegisteredError from error
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == normalise_email(email)))
    if user is None:
        verify_password(password, DUMMY_PASSWORD_HASH)
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
