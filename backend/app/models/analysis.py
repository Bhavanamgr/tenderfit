from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, false, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class TenderAnalysis(Base):
    __tablename__ = "tender_analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("tender_documents.id", ondelete="CASCADE"), index=True
    )
    overall_result: Mapped[str] = mapped_column(String(20))
    profile_snapshot: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    results: Mapped[list["EligibilityResult"]] = relationship(
        cascade="all, delete-orphan", order_by="EligibilityResult.id"
    )


class EligibilityResult(Base):
    __tablename__ = "eligibility_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("tender_analyses.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(Text)
    page_number: Mapped[int]
    source_quote: Mapped[str] = mapped_column(Text)
    is_mandatory: Mapped[bool] = mapped_column(Boolean)
    result: Mapped[str] = mapped_column(String(20))
    explanation: Mapped[str] = mapped_column(Text)
    user_confirmed: Mapped[bool] = mapped_column(Boolean, server_default=false())
