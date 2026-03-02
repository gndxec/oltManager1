from typing import List, Optional
from datetime import datetime, timezone

from apps.alarms.domain.entities.alarm import AlarmEntity, AlarmStatus, AlarmSeverity
from apps.alarms.domain.repositories.alarm_repository import IAlarmRepository
from apps.alarms.application.dtos.alarm_dto import (
    AcknowledgeAlarmDTO, ResolveAlarmDTO, AlarmResponseDTO, AlarmSummaryDTO
)
from shared.exceptions import NotFoundException


def _to_dto(alarm: AlarmEntity) -> AlarmResponseDTO:
    return AlarmResponseDTO(
        id=alarm.id,
        olt_id=alarm.olt_id,
        trap_id=alarm.trap_id,
        title=alarm.title,
        description=alarm.description,
        severity=alarm.severity.value,
        status=alarm.status.value,
        source_ip=alarm.source_ip,
        trap_oid=alarm.trap_oid,
        raised_at=alarm.raised_at,
        acknowledged_at=alarm.acknowledged_at,
        acknowledged_by_id=alarm.acknowledged_by_id,
        resolved_at=alarm.resolved_at,
        resolved_by_id=alarm.resolved_by_id,
        notes=alarm.notes,
    )


class ListAlarmsUseCase:
    def __init__(self, repo: IAlarmRepository):
        self._repo = repo

    def execute(
        self,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        olt_id: Optional[int] = None,
    ) -> List[AlarmResponseDTO]:
        status_enum = AlarmStatus(status) if status else None
        severity_enum = AlarmSeverity(severity) if severity else None
        alarms = self._repo.find_all(status=status_enum, severity=severity_enum, olt_id=olt_id)
        return [_to_dto(a) for a in alarms]


class GetAlarmUseCase:
    def __init__(self, repo: IAlarmRepository):
        self._repo = repo

    def execute(self, alarm_id: int) -> AlarmResponseDTO:
        alarm = self._repo.find_by_id(alarm_id)
        if not alarm:
            raise NotFoundException("Alarma", str(alarm_id))
        return _to_dto(alarm)


class AcknowledgeAlarmUseCase:
    def __init__(self, repo: IAlarmRepository):
        self._repo = repo

    def execute(self, dto: AcknowledgeAlarmDTO) -> AlarmResponseDTO:
        alarm = self._repo.find_by_id(dto.alarm_id)
        if not alarm:
            raise NotFoundException("Alarma", str(dto.alarm_id))
        if alarm.status != AlarmStatus.ACTIVE:
            from shared.exceptions import DomainException
            raise DomainException(
                f"Solo se pueden reconocer alarmas activas. Estado actual: {alarm.status.value}",
                "INVALID_STATE"
            )
        alarm.status = AlarmStatus.ACKNOWLEDGED
        alarm.acknowledged_at = datetime.now(timezone.utc)
        alarm.acknowledged_by_id = dto.user_id
        if dto.notes:
            alarm.notes = dto.notes
        updated = self._repo.update(alarm)
        return _to_dto(updated)


class ResolveAlarmUseCase:
    def __init__(self, repo: IAlarmRepository):
        self._repo = repo

    def execute(self, dto: ResolveAlarmDTO) -> AlarmResponseDTO:
        alarm = self._repo.find_by_id(dto.alarm_id)
        if not alarm:
            raise NotFoundException("Alarma", str(dto.alarm_id))
        if alarm.status == AlarmStatus.RESOLVED:
            from shared.exceptions import DomainException
            raise DomainException("La alarma ya está resuelta.", "INVALID_STATE")
        alarm.status = AlarmStatus.RESOLVED
        alarm.resolved_at = datetime.now(timezone.utc)
        alarm.resolved_by_id = dto.user_id
        if dto.notes:
            alarm.notes = dto.notes
        updated = self._repo.update(alarm)
        return _to_dto(updated)


class GetAlarmSummaryUseCase:
    def __init__(self, repo: IAlarmRepository):
        self._repo = repo

    def execute(self, olt_id: Optional[int] = None) -> AlarmSummaryDTO:
        counts = self._repo.count_active_by_severity(olt_id=olt_id)
        return AlarmSummaryDTO(
            total_active=sum(counts.values()),
            critical=counts.get("critical", 0),
            major=counts.get("major", 0),
            minor=counts.get("minor", 0),
            warning=counts.get("warning", 0),
            informational=counts.get("informational", 0),
        )
