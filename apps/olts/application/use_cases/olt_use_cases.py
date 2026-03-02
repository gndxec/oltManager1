from typing import List
from apps.olts.domain.entities.olt import OltEntity
from apps.olts.domain.repositories.olt_repository import IOltRepository
from apps.olts.application.dtos.olt_dto import CreateOltDTO, UpdateOltDTO, OltResponseDTO
from shared.exceptions import AlreadyExistsException, NotFoundException


def _entity_to_dto(olt: OltEntity) -> OltResponseDTO:
    return OltResponseDTO(
        id=str(olt.id),
        name=olt.name,
        ip_address=olt.ip_address,
        snmp_port=olt.snmp_port,
        ssh_port=olt.ssh_port,
        is_active=olt.is_active,
        registered_at=olt.registered_at,
        created_by_id=olt.created_by_id,
    )


class CreateOltUseCase:
    def __init__(self, repo: IOltRepository):
        self._repo = repo

    def execute(self, dto: CreateOltDTO) -> OltResponseDTO:
        if self._repo.exists_name(dto.name):
            raise AlreadyExistsException("OLT", f"name={dto.name}")
        if self._repo.exists_ip(dto.ip_address):
            raise AlreadyExistsException("OLT", f"ip={dto.ip_address}")

        olt = OltEntity.create(
            name=dto.name,
            ip_address=dto.ip_address,
            password=dto.password,
            snmp_port=dto.snmp_port,
            ssh_port=dto.ssh_port,
            created_by_id=dto.created_by_id,
        )
        saved = self._repo.create(olt)
        return _entity_to_dto(saved)


class ListOltsUseCase:
    def __init__(self, repo: IOltRepository):
        self._repo = repo

    def execute(self) -> List[OltResponseDTO]:
        olts = self._repo.find_all()
        return [_entity_to_dto(o) for o in olts]


class GetOltUseCase:
    def __init__(self, repo: IOltRepository):
        self._repo = repo

    def execute(self, olt_id: str) -> OltResponseDTO:
        olt = self._repo.find_by_id(olt_id)
        if not olt:
            raise NotFoundException("OLT", olt_id)
        return _entity_to_dto(olt)


class UpdateOltUseCase:
    def __init__(self, repo: IOltRepository):
        self._repo = repo

    def execute(self, dto: UpdateOltDTO) -> OltResponseDTO:
        olt = self._repo.find_by_id(dto.olt_id)
        if not olt:
            raise NotFoundException("OLT", dto.olt_id)

        if dto.name and dto.name != olt.name:
            if self._repo.exists_name(dto.name, exclude_id=dto.olt_id):
                raise AlreadyExistsException("OLT", f"name={dto.name}")
            olt.name = dto.name

        if dto.ip_address and dto.ip_address != olt.ip_address:
            if self._repo.exists_ip(dto.ip_address, exclude_id=dto.olt_id):
                raise AlreadyExistsException("OLT", f"ip={dto.ip_address}")
            olt.ip_address = dto.ip_address

        if dto.password is not None:
            olt.password = dto.password
        if dto.snmp_port is not None:
            olt.snmp_port = dto.snmp_port
        if dto.ssh_port is not None:
            olt.ssh_port = dto.ssh_port
        if dto.is_active is not None:
            olt.is_active = dto.is_active

        updated = self._repo.update(olt)
        return _entity_to_dto(updated)


class DeleteOltUseCase:
    def __init__(self, repo: IOltRepository):
        self._repo = repo

    def execute(self, olt_id: str) -> None:
        olt = self._repo.find_by_id(olt_id)
        if not olt:
            raise NotFoundException("OLT", olt_id)
        self._repo.delete(olt_id)
