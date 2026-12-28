from google import genai
from google.genai import errors, types

from app.core.config import settings
from app.models.chunk import EMBEDDING_SIZE

BATCH_SIZE = 100  # max texts per embed request


class EmbeddingError(Exception):
    pass


def embed_texts(texts: list[str]) -> list[list[float]]:
    client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
    vectors: list[list[float]] = []
    try:
        for start in range(0, len(texts), BATCH_SIZE):
            result = client.models.embed_content(
                model=settings.gemini_embedding_model,
                contents=texts[start : start + BATCH_SIZE],
                config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_SIZE),
            )
            vectors.extend(embedding.values for embedding in result.embeddings)
    except errors.APIError as error:
        raise EmbeddingError("The AI service could not process this tender. Please try again.") from error
    return vectors
