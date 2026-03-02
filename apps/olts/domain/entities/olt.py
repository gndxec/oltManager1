from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import uuid


@dataclass
class OltEntity:
    id: Optional[uuid.UUID]
    name: str
    ip_address: str
    password: str
    snmp_port: int
    ssh_port: int
    is_active: bool
    registered_at: Optional[datetime]
    created_by_id: Optional[int]

    @classmethod
    def create(cls, name: str, ip_address: str, password: str,
               snmp_port: int, ssh_port: int, created_by_id: int) -> 'OltEntity':
        return cls(
            id=None,
            name=name,
            ip_address=ip_address,
            password=password,
            snmp_port=snmp_port,
            ssh_port=ssh_port,
            is_active=True,
            registered_at=None,
            created_by_id=created_by_id,
        )
