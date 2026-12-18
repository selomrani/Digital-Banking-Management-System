from abc import ABC, abstractmethod

from app.models.user import StatutUtilisateur, User
from app.schemas.user import UserCreate, UserUpdate


class UserService(ABC):
    @abstractmethod
    def get_by_id(self, user_id: int) -> User:
        raise NotImplementedError

    @abstractmethod
    def list(
        self,
        *,
        search: str | None = None,
        status: StatutUtilisateur | None = None,
        role_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[User], int]:
        raise NotImplementedError

    @abstractmethod
    def create(self, data: UserCreate) -> User:
        raise NotImplementedError

    @abstractmethod
    def update(self, user_id: int, data: UserUpdate) -> User:
        raise NotImplementedError
