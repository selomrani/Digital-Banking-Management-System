from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.compte import Compte, StatutCompte, TypeCompte


class CompteRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, compte_id: int) -> Compte | None:
        return self.session.get(Compte, compte_id)

    def get_by_id_for_update(self, compte_id: int) -> Compte | None:
        statement = select(Compte).where(Compte.id == compte_id).with_for_update()
        return self.session.scalar(statement)

    def get_by_numero(self, numero: str) -> Compte | None:
        statement = select(Compte).where(Compte.numerocompte == numero)
        return self.session.scalar(statement)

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
        filters = []
        if user_id is not None:
            filters.append(Compte.iduser == user_id)
        if type_compte is not None:
            filters.append(Compte.typecompte == type_compte)
        if statut is not None:
            filters.append(Compte.statut == statut)
        if search:
            filters.append(Compte.numerocompte.ilike(f"%{search.strip()}%"))

        statement = select(Compte).where(*filters).order_by(Compte.id).offset(offset).limit(limit)
        count_statement = select(func.count()).select_from(Compte).where(*filters)
        comptes = list(self.session.scalars(statement).all())
        total = self.session.scalar(count_statement) or 0
        return comptes, total

    def create(self, compte: Compte) -> Compte:
        self.session.add(compte)
        self.session.flush()
        return compte

    def update_status(self, compte: Compte, statut: StatutCompte) -> Compte:
        compte.statut = statut
        self.session.flush()
        return compte

    def update_balance(self, compte: Compte, balance: Decimal) -> Compte:
        compte.solde = balance
        self.session.flush()
        return compte
