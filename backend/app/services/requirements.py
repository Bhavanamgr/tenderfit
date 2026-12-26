from sqlalchemy.orm import Session

from app.ai.extraction import extract_requirements
from app.models import ExtractedRequirement, TenderDocument


def run_extraction(db: Session, tender: TenderDocument) -> list[ExtractedRequirement]:
    pages = [(page.page_number, page.text) for page in tender.pages]
    results = extract_requirements(pages)

    # Replace any earlier results for this tender.
    tender.requirements = [
        ExtractedRequirement(
            category=draft.category,
            description=draft.description,
            is_mandatory=draft.is_mandatory,
            page_number=draft.page_number,
            source_quote=draft.source_quote,
            amount_rupees=draft.amount_rupees,
            years=draft.years,
            certificate_name=draft.certificate_name,
            quote_verified=verified,
            review_status="pending" if verified else "needs_review",
        )
        for draft, verified in results
    ]
    db.commit()
    return tender.requirements
