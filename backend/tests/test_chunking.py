from app.document_processing.chunking import split_page_text


def test_short_page_is_one_chunk():
    assert split_page_text("Line one\nLine two") == ["Line one Line two"]


def test_blank_lines_are_ignored():
    assert split_page_text("\n\n  First  \n\n\nSecond\n") == ["First Second"]


def test_long_page_is_split_into_small_chunks():
    page = "\n".join(f"This is sentence number {n} of a long tender page." for n in range(100))
    chunks = split_page_text(page, max_characters=200)
    assert len(chunks) > 1
    assert all(len(chunk) <= 200 for chunk in chunks)
    assert " ".join(chunks) == " ".join(line for line in page.splitlines())


def test_empty_page_has_no_chunks():
    assert split_page_text("   \n  ") == []
