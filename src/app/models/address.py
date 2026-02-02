from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from ..core.db.database import Base


class Address(Base):
    __tablename__ = "address"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(50), index=True)

    city_locality: Mapped[str] = mapped_column(String(100))
    state_province: Mapped[str] = mapped_column(String(100), index=True)
    postal_code: Mapped[str] = mapped_column(String(20), index=True)
    country_code: Mapped[str] = mapped_column(String(2), index=True)

    address_line1: Mapped[str] = mapped_column(String(200))
    address_line2: Mapped[Optional[str]] = mapped_column(String(200), default=None)
    address_line3: Mapped[Optional[str]] = mapped_column(String(200), default=None)

    email: Mapped[Optional[str]] = mapped_column(String(254), default=None, index=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(150), default=None)

    address_residential_indicator: Mapped[str] = mapped_column(
        String(10),
        default="unknown",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default_factory=lambda: datetime.now(UTC),
    )
