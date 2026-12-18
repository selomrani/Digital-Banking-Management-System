from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ResourceNotFoundException
from app.models.user import StatutUtilisateur, User
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService


class UserServiceImpl(UserService):
    def __init__(
        self,
        session: Session,
        user_repository: UserRepository,
        role_repository: RoleRepository,
    ):
        self.session = session
        self.user_repository = user_repository
        self.role_repository = role_repository

    def get_by_id(self, user_id: int) -> User:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise ResourceNotFoundException("User not found")
        return user

    def list(
        self,
        *,
        search: str | None = None,
        status: StatutUtilisateur | None = None,
        role_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[User], int]:
        return self.user_repository.list(
            search=search,
            status=status,
            role_id=role_id,
            offset=offset,
            limit=limit,
        )

    def create(self, data: UserCreate) -> User:
        if self.user_repository.get_by_email(data.email):
            raise ConflictException("Email is already in use")
        if self.role_repository.get_by_id(data.id_role) is None:
            raise ResourceNotFoundException("Role not found")

        user = User(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            id_role=data.id_role,
        )
        try:
            self.user_repository.create(user)
            self.session.commit()
            self.session.refresh(user)
            return user
        except Exception:
            self.session.rollback()
            raise

    def update(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_by_id(user_id)
        changes = data.model_dump(exclude_unset=True)
        if data.email and data.email != user.email and self.user_repository.get_by_email(data.email):
            raise ConflictException("Email is already in use")

        try:
            self.user_repository.update(user, changes)
            self.session.commit()
            self.session.refresh(user)
            return user
        except Exception:
            self.session.rollback()
            raise
