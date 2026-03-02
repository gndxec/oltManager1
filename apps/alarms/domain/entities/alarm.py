from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from enum import Enum


class AlarmStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class AlarmSeverity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    WARNING = "warning"
    INFORMATIONAL = "informational"


@dataclass
class AlarmEntity:
    id: Optional[int]
    olt_id: int
    trap_id: int
    title: str
    description: str
    severity: AlarmSeverity
    status: AlarmStatus
    source_ip: str
    trap_oid: str
    raised_at: Optional[datetime]
    acknowledged_at: Optional[datetime]
    acknowledged_by_id: Optional[int]
    resolved_at: Optional[datetime]
    resolved_by_id: Optional[int]
    notes: Optional[str]

    @classmethod
    def from_trap(
        cls,
        olt_id: int,
        trap_id: int,
        title: str,
        description: str,
        severity: AlarmSeverity,
        source_ip: str,
        trap_oid: str,
    ) -> 'AlarmEntity':
        return cls(
            id=None,
            olt_id=olt_id,
            trap_id=trap_id,
            title=title,
            description=description,
            severity=severity,
            status=AlarmStatus.ACTIVE,
            source_ip=source_ip,
            trap_oid=trap_oid,
            raised_at=None,
            acknowledged_at=None,
            acknowledged_by_id=None,
            resolved_at=None,
            resolved_by_id=None,
            notes=None,
        )
