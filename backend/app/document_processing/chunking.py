MAX_CHUNK_CHARACTERS = 800


def split_page_text(text: str, max_characters: int = MAX_CHUNK_CHARACTERS) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if current and len(current) + 1 + len(line) > max_characters:
            chunks.append(current)
            current = line
        else:
            current = f"{current} {line}".strip()
    if current:
        chunks.append(current)
    return chunks
