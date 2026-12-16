from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Numeric, String, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TypeCompte(str, Enum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


class StatutCompte(str, Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class Compte(Base):
    __tablename__ = "comptes"
    __table_args__ = (UniqueConstraint("iduser", "typecompte", name="uq_compte_user_type"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    numerocompte: Mapped[str] = mapped_column(String(34), unique=True, nullable=False, index=True)
    solde: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=Decimal("0.00"), server_default=text("0.00"))
    typecompte: Mapped[TypeCompte] = mapped_column(SqlEnum(TypeCompte, name="type_compte"), nullable=False)
    statut: Mapped[StatutCompte] = mapped_column(SqlEnum(StatutCompte, name="statut_compte"), nullable=False, default=StatutCompte.ACTIF, server_default=StatutCompte.ACTIF.value)
    dateouverture: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    iduser: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
