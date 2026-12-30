import json
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dates import india_today
from app.eligibility_engine.rules import (
    ELIGIBLE,
    UNCLEAR,
    RuleResult,
    check_requirement,
    overall_result,
)
from app.models import (
    BusinessProfile,
    EligibilityResult,
    ExtractedRequirement,
    TenderAnalysis,
    TenderDocument,
)
from app.schemas.analysis import AnalysisRead
from app.schemas.profile import ProfileData
from app.services.profile import get_profile


class AnalysisError(Exception):
    pass


class ResultNotFoundError(Exception):
    pass


def today() -> date:
    return india_today()


def snapshot_of(profile: BusinessProfile) -> dict:
    return ProfileData.model_validate(profile).model_dump(mode="json")


def same_profile(first: dict, second: dict) -> bool:
    # The order of rows in a list (turnovers, certificates, projects) doesn't matter.
    def normalised(snapshot: dict) -> dict:
        result = dict(snapshot)
        for key in ("turnovers", "certifications", "projects"):
            result[key] = sorted(json.dumps(row, sort_keys=True) for row in snapshot.get(key, []))
        return result

    return normalised(first) == normalised(second)


def requirement_key(item: ExtractedRequirement | EligibilityResult) -> tuple:
    return (item.category, item.description, item.page_number, item.source_quote, item.is_mandatory)


def check_freshness(db: Session, tender: TenderDocument, analysis: TenderAnalysis) -> AnalysisRead:
    """Says whether the profile or the requirements changed after this check was run."""
    profile = get_profile(db, tender.user_id)
    profile_changed = profile is None or not same_profile(analysis.profile_snapshot, snapshot_of(profile))
    checked_requirements = sorted(requirement_key(row) for row in analysis.results)
    current_requirements = sorted(requirement_key(item) for item in tender.requirements)
    return AnalysisRead.model_validate(analysis).model_copy(
        update={
            "profile_changed": profile_changed,
            "requirements_changed": checked_requirements != current_requirements,
        }
    )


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
        profile_snapshot=snapshot_of(profile),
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


def effective_result(row: EligibilityResult) -> str:
    # An unclear result that the user confirmed counts as a pass.
    return ELIGIBLE if row.user_confirmed else row.result


def recalculate_overall(analysis: TenderAnalysis) -> None:
    checked = [(row, RuleResult(effective_result(row), "")) for row in analysis.results]
    analysis.overall_result = overall_result(checked)


def set_confirmation(
    db: Session, tender: TenderDocument, analysis_id: int, result_id: int, confirmed: bool
) -> TenderAnalysis:
    analysis = db.scalar(
        select(TenderAnalysis).where(
            TenderAnalysis.id == analysis_id, TenderAnalysis.document_id == tender.id
        )
    )
    if analysis is None:
        raise ResultNotFoundError
    row = next((item for item in analysis.results if item.id == result_id), None)
    if row is None:
        raise ResultNotFoundError
    if row.result != UNCLEAR:
        raise AnalysisError("Only unclear results can be confirmed by you.")

    row.user_confirmed = confirmed
    recalculate_overall(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis
