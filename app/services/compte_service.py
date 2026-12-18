from abc import ABC, abstractmethod

from app.models.compte import Compte, StatutCompte, TypeCompte


class CompteService(ABC):
    @abstractmethod
    def get_by_id(self, compte_id: int) -> Compte:
        raise NotImplementedError

    @abstractmethod
    def list(
        self,
        *,
        user_id: int | None = None,
        type_compte: TypeCompte | None = None,
        statut: StatutCompte | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Compte], int]:
        raise NotImplementedError

    @abstractmethod
    def create(self, user_id: int, type_compte: TypeCompte) -> Compte:
        raise NotImplementedError

    @abstractmethod
    def update_status(self, compte_id: int, statut: StatutCompte) -> Compte:
        raise NotImplementedError
