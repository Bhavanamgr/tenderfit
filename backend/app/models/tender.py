from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class TenderDocument(Base):
    __tablename__ = "tender_documents"
    __table_args__ = (UniqueConstraint("user_id", "file_hash"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    filename: Mapped[str] = mapped_column(String(255))
    storage_name: Mapped[str] = mapped_column(String(100), unique=True)
    file_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(20), server_default="processing")
    page_count: Mapped[int | None]
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    pages: Mapped[list["DocumentPage"]] = relationship(
        cascade="all, delete-orphan", order_by="DocumentPage.page_number"
    )
    requirements: Mapped[list["ExtractedRequirement"]] = relationship(
        cascade="all, delete-orphan",
        order_by="(ExtractedRequirement.page_number, ExtractedRequirement.id)",
    )


class DocumentPage(Base):
    __tablename__ = "document_pages"
    __table_args__ = (UniqueConstraint("document_id", "page_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("tender_documents.id", ondelete="CASCADE")
    )
    page_number: Mapped[int]
    text: Mapped[str] = mapped_column(Text)


class ExtractedRequirement(Base):
    __tablename__ = "extracted_requirements"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("tender_documents.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(Text)
    is_mandatory: Mapped[bool] = mapped_column(Boolean)
    page_number: Mapped[int]
    source_quote: Mapped[str] = mapped_column(Text)
    amount_rupees: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    years: Mapped[int | None]
    certificate_name: Mapped[str | None] = mapped_column(String(200))
    quote_verified: Mapped[bool] = mapped_column(Boolean)
    review_status: Mapped[str] = mapped_column(String(20))
