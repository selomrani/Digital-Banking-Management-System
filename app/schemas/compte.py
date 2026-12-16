from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.compte import StatutCompte, TypeCompte


class CompteCreate(BaseModel):
    iduser: int = Field(gt=0)
    typecompte: TypeCompte


class CompteUpdate(BaseModel):
    statut: StatutCompte


class CompteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numerocompte: str
    solde: Decimal
    typecompte: TypeCompte
    statut: StatutCompte
    dateouverture: datetime
    iduser: int
