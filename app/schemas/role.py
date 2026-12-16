from pydantic import BaseModel, ConfigDict

from app.models.role import NomRole


class RoleCreate(BaseModel):
    nom: NomRole


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: NomRole
