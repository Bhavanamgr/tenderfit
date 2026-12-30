from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.dates import india_today
from app.services.analysis import today


def test_today_uses_india_time():
    assert india_today() == datetime.now(ZoneInfo("Asia/Kolkata")).date()
    assert today() == india_today()
