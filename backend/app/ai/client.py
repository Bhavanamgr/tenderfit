import importlib
from functools import cache

from google import genai
from google.genai import errors, types

from app.core.config import settings

TIMEOUT_MILLISECONDS = 120_000


@cache
def get_client() -> genai.Client:
    """One shared Gemini client. Calls give up after two minutes instead of hanging."""
    return genai.Client(
        api_key=settings.gemini_api_key.get_secret_value(),
        http_options=types.HttpOptions(timeout=TIMEOUT_MILLISECONDS),
    )


def _network_errors() -> tuple[type[Exception], ...]:
    # The SDK uses httpx or its fork httpx2. A timeout or lost connection raises
    # their errors, not Gemini's APIError, so both are caught.
    found = []
    for module_name in ("httpx", "httpx2"):
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        found.append(module.TransportError)
    return tuple(found)


# Errors that mean "the AI service failed", so the user gets a clear message instead of a crash.
AI_SERVICE_ERRORS: tuple[type[Exception], ...] = (errors.APIError, *_network_errors())
