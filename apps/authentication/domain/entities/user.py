from dataclasses import dataclass
from typing import Optional
import uuid


@dataclass
class UserEntity:
    id: Optional[uuid.UUID]
    username: str
    email: str
    first_name: str
    last_name: str
    is_active: bool
    is_staff: bool
    password: Optional[str] = None  # Hashed, never plain text

    @classmethod
    def create(cls, username: str, email: str, first_name: str,
               last_name: str, password: str) -> 'UserEntity':
        return cls(
            id=None,
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_active=True,
            is_staff=False,
            password=password,
        )
