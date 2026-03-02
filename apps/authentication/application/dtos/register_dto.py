from dataclasses import dataclass


@dataclass
class RegisterUserDTO:
    username: str
    email: str
    first_name: str
    last_name: str
    password: str


@dataclass
class RegisterUserResponseDTO:
    id: str
    username: str
    email: str
    first_name: str
    last_name: str
