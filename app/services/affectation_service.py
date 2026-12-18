from abc import ABC, abstractmethod

from app.models.affectation import Affectation


class AffectationService(ABC):
    @abstractmethod
    def list(
        self,
        *,
        client_id: int | None = None,
        manager_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Affectation], int]:
        raise NotImplementedError

    @abstractmethod
    def assign(self, client_id: int, manager_id: int) -> Affectation:
        raise NotImplementedError
