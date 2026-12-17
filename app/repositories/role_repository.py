from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.role import NomRole, Role


class RoleRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, role_id: int) -> Role | None:
        return self.session.get(Role, role_id)

    def get_by_name(self, name: NomRole) -> Role | None:
        statement = select(Role).where(Role.nom == name)
        return self.session.scalar(statement)

    def list(self, *, offset: int = 0, limit: int = 50) -> tuple[list[Role], int]:
        statement = select(Role).order_by(Role.id).offset(offset).limit(limit)
        count_statement = select(func.count()).select_from(Role)
        roles = list(self.session.scalars(statement).all())
        total = self.session.scalar(count_statement) or 0
        return roles, total

    def create(self, role: Role) -> Role:
        self.session.add(role)
        self.session.flush()
        return role
