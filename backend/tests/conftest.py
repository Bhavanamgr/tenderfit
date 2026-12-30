from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import ai_limiter, clear_login_limits
from app.database.base import Base
from app.database.session import get_db
from app.main import app

test_engine = create_engine(settings.database_url.set(database="tenderfit_test"))


def get_test_db() -> Iterator[Session]:
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def client() -> Iterator[TestClient]:
    with test_engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    clear_login_limits()
    ai_limiter.clear()
    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
