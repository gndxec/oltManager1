from typing import Optional, List
from apps.traps.domain.entities.trap import TrapEntity, TrapSeverity
from apps.traps.domain.repositories.trap_repository import ITrapRepository
from apps.traps.infrastructure.models.trap_model import TrapModel


class DjangoTrapRepository(ITrapRepository):

    def _to_entity(self, m: TrapModel) -> TrapEntity:
        return TrapEntity(
            id=m.pk,
            olt_id=m.olt_id,
            source_ip=m.source_ip,
            oid=m.oid,
            trap_type=m.trap_type,
            severity=TrapSeverity(m.severity),
            varbinds=m.varbinds,
            raw_data=m.raw_data,
            received_at=m.received_at,
            processed=m.processed,
            processing_error=m.processing_error,
        )

    def create(self, trap: TrapEntity) -> TrapEntity:
        model = TrapModel.objects.create(
            olt_id=trap.olt_id,
            source_ip=trap.source_ip,
            oid=trap.oid,
            trap_type=trap.trap_type,
            severity=trap.severity.value,
            varbinds=trap.varbinds,
            raw_data=trap.raw_data,
            processed=trap.processed,
        )
        return self._to_entity(model)

    def find_by_id(self, trap_id: int) -> Optional[TrapEntity]:
        try:
            return self._to_entity(TrapModel.objects.get(pk=trap_id))
        except TrapModel.DoesNotExist:
            return None

    def find_by_olt(self, olt_id: int, limit: int = 100) -> List[TrapEntity]:
        qs = TrapModel.objects.filter(olt_id=olt_id)[:limit]
        return [self._to_entity(m) for m in qs]

    def find_unprocessed(self, limit: int = 50) -> List[TrapEntity]:
        qs = TrapModel.objects.filter(processed=False, processing_error__isnull=True)[:limit]
        return [self._to_entity(m) for m in qs]

    def mark_as_processed(self, trap_id: int) -> None:
        TrapModel.objects.filter(pk=trap_id).update(processed=True, processing_error=None)

    def mark_as_failed(self, trap_id: int, error: str) -> None:
        TrapModel.objects.filter(pk=trap_id).update(processed=False, processing_error=error)
