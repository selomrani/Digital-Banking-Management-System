from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Retrait(Base):
    __tablename__ = "retraits"

    idtransaction: Mapped[int] = mapped_column(ForeignKey("transactions.id", ondelete="RESTRICT"), primary_key=True)
    idcompte: Mapped[int] = mapped_column(ForeignKey("comptes.id", ondelete="RESTRICT"), nullable=False, index=True)
