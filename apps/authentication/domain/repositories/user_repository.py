from abc import ABC, abstractmethod
from typing import Optional
from apps.authentication.domain.entities.user import UserEntity


class IUserRepository(ABC):

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[UserEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[UserEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, user_id) -> Optional[UserEntity]:
        raise NotImplementedError

    @abstractmethod
    def create(self, user: UserEntity) -> UserEntity:
        raise NotImplementedError

    @abstractmethod
    def exists_username(self, username: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def exists_email(self, email: str) -> bool:
        raise NotImplementedError
