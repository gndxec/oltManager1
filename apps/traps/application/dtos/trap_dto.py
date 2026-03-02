from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from datetime import datetime
from apps.traps.domain.entities.trap import TrapSeverity


@dataclass
class IngestTrapDTO:
    """DTO para recibir un trap entrante (desde el listener SNMP o HTTP)"""
    source_ip: str
    oid: str
    varbinds: Dict[str, Any]
    raw_data: str


@dataclass
class TrapResponseDTO:
    id: int
    olt_id: int
    source_ip: str
    oid: str
    trap_type: str
    severity: str
    varbinds: Dict[str, Any]
    received_at: Optional[datetime]
    processed: bool
    processing_error: Optional[str]
