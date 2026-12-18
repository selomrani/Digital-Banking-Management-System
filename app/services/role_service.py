from abc import ABC, abstractmethod

from app.models.role import Role
from app.schemas.role import RoleCreate


class RoleService(ABC):
    @abstractmethod
    def get_by_id(self, role_id: int) -> Role:
        raise NotImplementedError

    @abstractmethod
    def list(self, *, offset: int = 0, limit: int = 50) -> tuple[list[Role], int]:
        raise NotImplementedError

    @abstractmethod
    def create(self, data: RoleCreate) -> Role:
        raise NotImplementedError
