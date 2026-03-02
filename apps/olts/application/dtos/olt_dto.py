from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class CreateOltDTO:
    name: str
    ip_address: str
    password: str
    snmp_port: int
    ssh_port: int
    created_by_id: int


@dataclass
class UpdateOltDTO:
    olt_id: str
    name: Optional[str] = None
    ip_address: Optional[str] = None
    password: Optional[str] = None
    snmp_port: Optional[int] = None
    ssh_port: Optional[int] = None
    is_active: Optional[bool] = None


@dataclass
class OltResponseDTO:
    id: str
    name: str
    ip_address: str
    snmp_port: int
    ssh_port: int
    is_active: bool
    registered_at: Optional[datetime]
    created_by_id: Optional[int]
