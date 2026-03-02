from abc import ABC, abstractmethod
from typing import Optional, List
from apps.traps.domain.entities.trap import TrapEntity


class ITrapRepository(ABC):

    @abstractmethod
    def create(self, trap: TrapEntity) -> TrapEntity:
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, trap_id: int) -> Optional[TrapEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_olt(self, olt_id: int, limit: int = 100) -> List[TrapEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_unprocessed(self, limit: int = 50) -> List[TrapEntity]:
        raise NotImplementedError

    @abstractmethod
    def mark_as_processed(self, trap_id: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def mark_as_failed(self, trap_id: int, error: str) -> None:
        raise NotImplementedError
