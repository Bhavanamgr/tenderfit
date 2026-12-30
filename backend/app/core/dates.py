from datetime import date, datetime
from zoneinfo import ZoneInfo

INDIA = ZoneInfo("Asia/Kolkata")


def india_today() -> date:
    # The server may run in UTC, which is a day behind India before 5:30 am.
    return datetime.now(INDIA).date()
