from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AffectationCreate(BaseModel):
    idclient: int = Field(gt=0)
    idgestionnaire: int = Field(gt=0)


class AffectationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    idclient: int
    idgestionnaire: int
    date_affectation: datetime
