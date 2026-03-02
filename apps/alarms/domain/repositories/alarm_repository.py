from abc import ABC, abstractmethod
from typing import Optional, List
from apps.alarms.domain.entities.alarm import AlarmEntity, AlarmStatus, AlarmSeverity


class IAlarmRepository(ABC):

    @abstractmethod
    def create(self, alarm: AlarmEntity) -> AlarmEntity:
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, alarm_id: int) -> Optional[AlarmEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_all(self, status: Optional[AlarmStatus] = None,
                 severity: Optional[AlarmSeverity] = None,
                 olt_id: Optional[int] = None) -> List[AlarmEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_by_olt(self, olt_id: int) -> List[AlarmEntity]:
        raise NotImplementedError

    @abstractmethod
    def find_active_by_olt_and_oid(self, olt_id: int, trap_oid: str) -> Optional[AlarmEntity]:
        raise NotImplementedError

    @abstractmethod
    def update(self, alarm: AlarmEntity) -> AlarmEntity:
        raise NotImplementedError

    @abstractmethod
    def count_active_by_severity(self, olt_id: Optional[int] = None) -> dict:
        raise NotImplementedError
