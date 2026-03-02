from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class TrapSeverity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    WARNING = "warning"
    INFORMATIONAL = "informational"
    CLEARED = "cleared"


@dataclass
class TrapEntity:
    id: Optional[int]
    olt_id: int
    source_ip: str
    oid: str                          # OID del trap recibido
    trap_type: str                    # Nombre descriptivo del trap
    severity: TrapSeverity
    varbinds: Dict[str, Any]          # Variables del trap en formato {oid: valor}
    raw_data: str                     # Dato crudo original
    received_at: Optional[datetime]
    processed: bool
    processing_error: Optional[str]

    @classmethod
    def create(
        cls,
        olt_id: int,
        source_ip: str,
        oid: str,
        trap_type: str,
        severity: TrapSeverity,
        varbinds: Dict[str, Any],
        raw_data: str,
    ) -> 'TrapEntity':
        return cls(
            id=None,
            olt_id=olt_id,
            source_ip=source_ip,
            oid=oid,
            trap_type=trap_type,
            severity=severity,
            varbinds=varbinds,
            raw_data=raw_data,
            received_at=None,
            processed=False,
            processing_error=None,
        )
