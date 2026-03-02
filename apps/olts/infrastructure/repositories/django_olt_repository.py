from typing import Optional, List
from apps.olts.domain.entities.olt import OltEntity
from apps.olts.domain.repositories.olt_repository import IOltRepository
from apps.olts.infrastructure.models.olt_model import OltModel


class DjangoOltRepository(IOltRepository):

    def _to_entity(self, model: OltModel) -> OltEntity:
        return OltEntity(
            id=model.pk,
            name=model.name,
            ip_address=model.ip_address,
            password=model.password,
            snmp_port=model.snmp_port,
            ssh_port=model.ssh_port,
            is_active=model.is_active,
            registered_at=model.registered_at,
            created_by_id=model.created_by_id,
        )

    def find_all(self) -> List[OltEntity]:
        return [self._to_entity(m) for m in OltModel.objects.select_related('created_by').all()]

    def find_by_id(self, olt_id) -> Optional[OltEntity]:
        try:
            return self._to_entity(OltModel.objects.get(pk=olt_id))
        except OltModel.DoesNotExist:
            return None

    def find_by_name(self, name: str) -> Optional[OltEntity]:
        try:
            return self._to_entity(OltModel.objects.get(name=name))
        except OltModel.DoesNotExist:
            return None

    def find_by_ip(self, ip_address: str) -> Optional[OltEntity]:
        try:
            return self._to_entity(OltModel.objects.get(ip_address=ip_address))
        except OltModel.DoesNotExist:
            return None

    def create(self, olt: OltEntity) -> OltEntity:
        model = OltModel.objects.create(
            name=olt.name,
            ip_address=olt.ip_address,
            password=olt.password,
            snmp_port=olt.snmp_port,
            ssh_port=olt.ssh_port,
            is_active=olt.is_active,
            created_by_id=olt.created_by_id,
        )
        return self._to_entity(model)

    def update(self, olt: OltEntity) -> OltEntity:
        OltModel.objects.filter(pk=olt.id).update(
            name=olt.name,
            ip_address=olt.ip_address,
            password=olt.password,
            snmp_port=olt.snmp_port,
            ssh_port=olt.ssh_port,
            is_active=olt.is_active,
        )
        return self.find_by_id(olt.id)

    def delete(self, olt_id) -> None:
        OltModel.objects.filter(pk=olt_id).delete()

    def exists_name(self, name: str, exclude_id=None) -> bool:
        qs = OltModel.objects.filter(name=name)
        if exclude_id:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()

    def exists_ip(self, ip_address: str, exclude_id=None) -> bool:
        qs = OltModel.objects.filter(ip_address=ip_address)
        if exclude_id:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()
