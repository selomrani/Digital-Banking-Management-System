from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.transaction import TypeTransaction


PositiveAmount = Annotated[Decimal, Field(gt=0, max_digits=15, decimal_places=2)]


class DepotCreate(BaseModel):
    idcompte: int = Field(gt=0)
    montant: PositiveAmount
    motif: str | None = Field(default=None, max_length=500)


class RetraitCreate(BaseModel):
    idcompte: int = Field(gt=0)
    montant: PositiveAmount
    motif: str | None = Field(default=None, max_length=500)


class VirementCreate(BaseModel):
    idcomptesource: int = Field(gt=0)
    idcompte_destination: int = Field(gt=0)
    montant: PositiveAmount
    motif: str | None = Field(default=None, max_length=500)


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: TypeTransaction
    montant: Decimal
    date: datetime
    motif: str | None


class TransactionFilter(BaseModel):
    type: TypeTransaction | None = None
    date_debut: datetime | None = None
    date_fin: datetime | None = None
    montant_min: Decimal | None = Field(default=None, ge=0)
    montant_max: Decimal | None = Field(default=None, ge=0)
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=100)

    @model_validator(mode="after")
    def validate_ranges(self) -> "TransactionFilter":
        if self.date_debut and self.date_fin and self.date_debut > self.date_fin:
            raise ValueError("date_debut doit précéder ou égaler date_fin")
        if self.montant_min is not None and self.montant_max is not None and self.montant_min > self.montant_max:
            raise ValueError("montant_min doit être inférieur ou égal à montant_max")
        return self
