from enum import Enum

from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class NomRole(str, Enum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[NomRole] = mapped_column(
        SqlEnum(NomRole),
        unique=True,
        nullable=False,
    )