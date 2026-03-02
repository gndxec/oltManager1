from typing import Optional, List
from django.db.models import Count, Q

from apps.alarms.domain.entities.alarm import AlarmEntity, AlarmStatus, AlarmSeverity
from apps.alarms.domain.repositories.alarm_repository import IAlarmRepository
from apps.alarms.infrastructure.models.alarm_model import AlarmModel


class DjangoAlarmRepository(IAlarmRepository):

    def _to_entity(self, m: AlarmModel) -> AlarmEntity:
        return AlarmEntity(
            id=m.pk,
            olt_id=m.olt_id,
            trap_id=m.trap_id,
            title=m.title,
            description=m.description,
            severity=AlarmSeverity(m.severity),
            status=AlarmStatus(m.status),
            source_ip=m.source_ip,
            trap_oid=m.trap_oid,
            raised_at=m.raised_at,
            acknowledged_at=m.acknowledged_at,
            acknowledged_by_id=m.acknowledged_by_id,
            resolved_at=m.resolved_at,
            resolved_by_id=m.resolved_by_id,
            notes=m.notes,
        )

    def create(self, alarm: AlarmEntity) -> AlarmEntity:
        model = AlarmModel.objects.create(
            olt_id=alarm.olt_id,
            trap_id=alarm.trap_id,
            title=alarm.title,
            description=alarm.description,
            severity=alarm.severity.value,
            status=alarm.status.value,
            source_ip=alarm.source_ip,
            trap_oid=alarm.trap_oid,
        )
        return self._to_entity(model)

    def find_by_id(self, alarm_id: int) -> Optional[AlarmEntity]:
        try:
            return self._to_entity(AlarmModel.objects.get(pk=alarm_id))
        except AlarmModel.DoesNotExist:
            return None

    def find_all(
        self,
        status: Optional[AlarmStatus] = None,
        severity: Optional[AlarmSeverity] = None,
        olt_id: Optional[int] = None,
    ) -> List[AlarmEntity]:
        qs = AlarmModel.objects.all()
        if status:
            qs = qs.filter(status=status.value)
        if severity:
            qs = qs.filter(severity=severity.value)
        if olt_id:
            qs = qs.filter(olt_id=olt_id)
        return [self._to_entity(m) for m in qs]

    def find_by_olt(self, olt_id: int) -> List[AlarmEntity]:
        return [self._to_entity(m) for m in AlarmModel.objects.filter(olt_id=olt_id)]

    def find_active_by_olt_and_oid(self, olt_id: int, trap_oid: str) -> Optional[AlarmEntity]:
        try:
            m = AlarmModel.objects.get(
                olt_id=olt_id,
                trap_oid=trap_oid,
                status__in=['active', 'acknowledged']
            )
            return self._to_entity(m)
        except AlarmModel.DoesNotExist:
            return None
        except AlarmModel.MultipleObjectsReturned:
            # Tomar la más reciente
            m = AlarmModel.objects.filter(
                olt_id=olt_id,
                trap_oid=trap_oid,
                status__in=['active', 'acknowledged']
            ).latest('raised_at')
            return self._to_entity(m)

    def update(self, alarm: AlarmEntity) -> AlarmEntity:
        AlarmModel.objects.filter(pk=alarm.id).update(
            status=alarm.status.value,
            severity=alarm.severity.value,
            acknowledged_at=alarm.acknowledged_at,
            acknowledged_by_id=alarm.acknowledged_by_id,
            resolved_at=alarm.resolved_at,
            resolved_by_id=alarm.resolved_by_id,
            notes=alarm.notes,
        )
        return self.find_by_id(alarm.id)

    def count_active_by_severity(self, olt_id: Optional[int] = None) -> dict:
        qs = AlarmModel.objects.filter(status='active')
        if olt_id:
            qs = qs.filter(olt_id=olt_id)
        result = qs.values('severity').annotate(count=Count('id'))
        return {row['severity']: row['count'] for row in result}
