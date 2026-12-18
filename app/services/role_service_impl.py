from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ResourceNotFoundException
from app.models.role import Role
from app.repositories.role_repository import RoleRepository
from app.schemas.role import RoleCreate
from app.services.role_service import RoleService


class RoleServiceImpl(RoleService):
    def __init__(self, session: Session, role_repository: RoleRepository):
        self.session = session
        self.role_repository = role_repository

    def get_by_id(self, role_id: int) -> Role:
        role = self.role_repository.get_by_id(role_id)
        if role is None:
            raise ResourceNotFoundException("Role not found")
        return role

    def list(self, *, offset: int = 0, limit: int = 50) -> tuple[list[Role], int]:
        return self.role_repository.list(offset=offset, limit=limit)

    def create(self, data: RoleCreate) -> Role:
        if self.role_repository.get_by_name(data.nom):
            raise ConflictException("Role already exists")

        role = Role(nom=data.nom)
        try:
            self.role_repository.create(role)
            self.session.commit()
            self.session.refresh(role)
            return role
        except Exception:
            self.session.rollback()
            raise
