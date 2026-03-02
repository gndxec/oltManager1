from apps.authentication.domain.entities.user import UserEntity
from apps.authentication.domain.repositories.user_repository import IUserRepository
from apps.authentication.application.dtos.register_dto import RegisterUserDTO, RegisterUserResponseDTO
from shared.exceptions import AlreadyExistsException


class RegisterUserUseCase:

    def __init__(self, user_repository: IUserRepository):
        self._repo = user_repository

    def execute(self, dto: RegisterUserDTO) -> RegisterUserResponseDTO:
        if self._repo.exists_username(dto.username):
            raise AlreadyExistsException("Usuario", f"username={dto.username}")

        if self._repo.exists_email(dto.email):
            raise AlreadyExistsException("Usuario", f"email={dto.email}")

        user = UserEntity.create(
            username=dto.username,
            email=dto.email,
            first_name=dto.first_name,
            last_name=dto.last_name,
            password=dto.password,
        )
        saved_user = self._repo.create(user)

        return RegisterUserResponseDTO(
            id=str(saved_user.id),
            username=saved_user.username,
            email=saved_user.email,
            first_name=saved_user.first_name,
            last_name=saved_user.last_name,
        )
