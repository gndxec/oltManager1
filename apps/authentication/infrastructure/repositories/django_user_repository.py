from typing import Optional
from django.contrib.auth.models import User
from apps.authentication.domain.entities.user import UserEntity
from apps.authentication.domain.repositories.user_repository import IUserRepository


class DjangoUserRepository(IUserRepository):

    def _to_entity(self, user: User) -> UserEntity:
        return UserEntity(
            id=user.pk,
            username=user.username,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            is_active=user.is_active,
            is_staff=user.is_staff,
        )

    def find_by_username(self, username: str) -> Optional[UserEntity]:
        try:
            user = User.objects.get(username=username)
            return self._to_entity(user)
        except User.DoesNotExist:
            return None

    def find_by_email(self, email: str) -> Optional[UserEntity]:
        try:
            user = User.objects.get(email=email)
            return self._to_entity(user)
        except User.DoesNotExist:
            return None

    def find_by_id(self, user_id) -> Optional[UserEntity]:
        try:
            user = User.objects.get(pk=user_id)
            return self._to_entity(user)
        except User.DoesNotExist:
            return None

    def create(self, user: UserEntity) -> UserEntity:
        django_user = User.objects.create_user(
            username=user.username,
            email=user.email,
            password=user.password,
            first_name=user.first_name,
            last_name=user.last_name,
        )
        return self._to_entity(django_user)

    def exists_username(self, username: str) -> bool:
        return User.objects.filter(username=username).exists()

    def exists_email(self, email: str) -> bool:
        return User.objects.filter(email=email).exists()
