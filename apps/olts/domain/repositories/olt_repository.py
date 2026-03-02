from abc import ABC, abstractmethod
from typing import Optional, List
from apps.olts.domain.entities.olt import OltEntity


class IOltRepository(ABC):

    @abstractmethod
    def find_all(self) -> List[OltEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, olt_id) -> Optional[OltEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_name(self, name: str) -> Optional[OltEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_ip(self, ip_address: str) -> Optional[OltEntity]:
        raise NotImplementedError

    @abstractmethod
    def create(self, olt: OltEntity) -> OltEntity:
        raise NotImplementedError

    @abstractmethod
    def update(self, olt: OltEntity) -> OltEntity:
        raise NotImplementedError

    @abstractmethod
    def delete(self, olt_id) -> None:
        raise NotImplementedError

    @abstractmethod
    def exists_name(self, name: str, exclude_id=None) -> bool:
        raise NotImplementedError

    @abstractmethod
    def exists_ip(self, ip_address: str, exclude_id=None) -> bool:
        raise NotImplementedError
