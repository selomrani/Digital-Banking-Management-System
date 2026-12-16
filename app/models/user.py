from enum import Enum

from sqlalchemy import Enum as SqlEnum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class StatutUtilisateur(str, Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    statut: Mapped[StatutUtilisateur] = mapped_column(
        SqlEnum(StatutUtilisateur),
        default=StatutUtilisateur.ACTIF,
        nullable=False,
    )
    id_role: Mapped[int] = mapped_column(ForeignKey("roles.id"))
    role = relationship("Role")
