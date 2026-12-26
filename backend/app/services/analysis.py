from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.eligibility_engine.rules import check_requirement, overall_result
from app.models import EligibilityResult, TenderAnalysis, TenderDocument
from app.schemas.profile import ProfileData
from app.services.profile import get_profile


class AnalysisError(Exception):
    pass


def today() -> date:
    return date.today()


def run_analysis(db: Session, tender: TenderDocument, user_id: int) -> TenderAnalysis:
    profile = get_profile(db, user_id)
    if profile is None:
        raise AnalysisError("Please create your business profile first.")
    if not tender.requirements:
        raise AnalysisError("Please analyse the tender with AI first.")

    current_day = today()
    checked = [
        (requirement, check_requirement(requirement, profile, current_day))
        for requirement in tender.requirements
    ]

    analysis = TenderAnalysis(
        document_id=tender.id,
        overall_result=overall_result(checked),
        profile_snapshot=ProfileData.model_validate(profile).model_dump(mode="json"),
        results=[
            EligibilityResult(
                category=requirement.category,
                description=requirement.description,
                page_number=requirement.page_number,
                source_quote=requirement.source_quote,
                is_mandatory=requirement.is_mandatory,
                result=rule.result,
                explanation=rule.explanation,
            )
            for requirement, rule in checked
        ],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def list_analyses(db: Session, tender_id: int) -> list[TenderAnalysis]:
    query = (
        select(TenderAnalysis)
        .where(TenderAnalysis.document_id == tender_id)
        .order_by(TenderAnalysis.id.desc())
    )
    return list(db.scalars(query))
