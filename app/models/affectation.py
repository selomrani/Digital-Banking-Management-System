from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Affectation(Base):
    __tablename__ = "affectations"

    id: Mapped[int] = mapped_column(primary_key=True)
    idclient: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    idgestionnaire: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    date_affectation: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
