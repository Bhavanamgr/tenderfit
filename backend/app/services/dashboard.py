from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TenderAnalysis, TenderDocument
from app.schemas.dashboard import DashboardRead, RecentCheck

RECENT_LIMIT = 5


def get_dashboard(db: Session, user_id: int) -> DashboardRead:
    tenders = list(db.scalars(select(TenderDocument).where(TenderDocument.user_id == user_id)))
    names = {tender.id: tender.filename for tender in tenders}

    # newest analysis per tender
    latest: dict[int, TenderAnalysis] = {}
    if names:
        analyses = db.scalars(
            select(TenderAnalysis)
            .where(TenderAnalysis.document_id.in_(list(names)))
            .order_by(TenderAnalysis.id.desc())
        )
        for analysis in analyses:
            latest.setdefault(analysis.document_id, analysis)

    results = [analysis.overall_result for analysis in latest.values()]
    recent = sorted(latest.values(), key=lambda analysis: analysis.id, reverse=True)[:RECENT_LIMIT]

    return DashboardRead(
        total_tenders=len(tenders),
        checked_tenders=len(latest),
        eligible=results.count("ELIGIBLE"),
        not_eligible=results.count("NOT_ELIGIBLE"),
        unclear=results.count("UNCLEAR"),
        recent=[
            RecentCheck(
                tender_id=analysis.document_id,
                filename=names[analysis.document_id],
                overall_result=analysis.overall_result,
                checked_at=analysis.created_at,
            )
            for analysis in recent
        ],
    )
