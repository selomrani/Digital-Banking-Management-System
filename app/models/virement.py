from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Virement(Base):
    __tablename__ = "virements"

    idtransaction: Mapped[int] = mapped_column(ForeignKey("transactions.id", ondelete="RESTRICT"), primary_key=True)
    idcomptesource: Mapped[int] = mapped_column(ForeignKey("comptes.id", ondelete="RESTRICT"), nullable=False, index=True)
    idcompte_destination: Mapped[int] = mapped_column(ForeignKey("comptes.id", ondelete="RESTRICT"), nullable=False, index=True)
