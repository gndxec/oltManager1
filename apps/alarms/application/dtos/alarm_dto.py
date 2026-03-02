from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class AcknowledgeAlarmDTO:
    alarm_id: int
    user_id: int
    notes: Optional[str] = None


@dataclass
class ResolveAlarmDTO:
    alarm_id: int
    user_id: int
    notes: Optional[str] = None


@dataclass
class AlarmResponseDTO:
    id: int
    olt_id: int
    trap_id: int
    title: str
    description: str
    severity: str
    status: str
    source_ip: str
    trap_oid: str
    raised_at: Optional[datetime]
    acknowledged_at: Optional[datetime]
    acknowledged_by_id: Optional[int]
    resolved_at: Optional[datetime]
    resolved_by_id: Optional[int]
    notes: Optional[str]


@dataclass
class AlarmSummaryDTO:
    total_active: int
    critical: int
    major: int
    minor: int
    warning: int
    informational: int
