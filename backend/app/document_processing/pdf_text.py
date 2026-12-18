from pathlib import Path

import pdfplumber


class PdfReadError(Exception):
    pass


def extract_page_texts(path: Path, max_pages: int) -> list[str]:
    try:
        with pdfplumber.open(path) as pdf:
            if len(pdf.pages) > max_pages:
                raise PdfReadError(f"The PDF must have {max_pages} pages or fewer")
            return [(page.extract_text() or "").replace("\x00", "") for page in pdf.pages]
    except PdfReadError:
        raise
    except Exception as error:
        raise PdfReadError("This PDF could not be read. It may be damaged or password-protected") from error
