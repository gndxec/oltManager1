"""
Caso de uso: IngestTrap
Responsabilidad: recibir un trap raw, identificar la OLT origen,
clasificarlo y persistirlo para procesamiento posterior.
"""
import json
from apps.traps.domain.entities.trap import TrapEntity
from apps.traps.domain.repositories.trap_repository import ITrapRepository
from apps.traps.domain.services.trap_mapper import resolve_trap_type
from apps.traps.application.dtos.trap_dto import IngestTrapDTO, TrapResponseDTO
from apps.olts.domain.repositories.olt_repository import IOltRepository
from shared.exceptions import NotFoundException


class IngestTrapUseCase:

    def __init__(self, trap_repo: ITrapRepository, olt_repo: IOltRepository):
        self._trap_repo = trap_repo
        self._olt_repo = olt_repo

    def execute(self, dto: IngestTrapDTO) -> TrapResponseDTO:
        # Buscar la OLT por IP origen
        olt = self._olt_repo.find_by_ip(dto.source_ip)
        if not olt:
            raise NotFoundException("OLT", f"ip={dto.source_ip}")

        # Resolver tipo y severidad desde el OID
        trap_type, severity = resolve_trap_type(dto.oid)

        trap = TrapEntity.create(
            olt_id=olt.id,
            source_ip=dto.source_ip,
            oid=dto.oid,
            trap_type=trap_type,
            severity=severity,
            varbinds=dto.varbinds,
            raw_data=dto.raw_data,
        )
        saved = self._trap_repo.create(trap)

        return TrapResponseDTO(
            id=saved.id,
            olt_id=saved.olt_id,
            source_ip=saved.source_ip,
            oid=saved.oid,
            trap_type=saved.trap_type,
            severity=saved.severity.value,
            varbinds=saved.varbinds,
            received_at=saved.received_at,
            processed=saved.processed,
            processing_error=saved.processing_error,
        )
