"""
Caso de uso: ProcessTrap
Responsabilidad: a partir de un trap persistido, crear o resolver alarmas.
Este caso de uso es invocado por Celery de forma asíncrona.

Lógica:
- Si el trap es "clearing": busca alarma activa con mismo OLT+OID y la resuelve.
- Si no: crea una nueva alarma activa (evitando duplicados).
"""
from apps.traps.domain.repositories.trap_repository import ITrapRepository
from apps.traps.domain.services.trap_mapper import is_clearing_trap
from apps.alarms.domain.entities.alarm import AlarmEntity, AlarmSeverity
from apps.alarms.domain.repositories.alarm_repository import IAlarmRepository
from shared.exceptions import NotFoundException


# Mapa de severidad de trap a severidad de alarma
_SEV_MAP = {
    "critical": AlarmSeverity.CRITICAL,
    "major": AlarmSeverity.MAJOR,
    "minor": AlarmSeverity.MINOR,
    "warning": AlarmSeverity.WARNING,
    "informational": AlarmSeverity.INFORMATIONAL,
    "cleared": AlarmSeverity.INFORMATIONAL,
}


class ProcessTrapUseCase:

    def __init__(self, trap_repo: ITrapRepository, alarm_repo: IAlarmRepository):
        self._trap_repo = trap_repo
        self._alarm_repo = alarm_repo

    def execute(self, trap_id: int) -> None:
        trap = self._trap_repo.find_by_id(trap_id)
        if not trap:
            raise NotFoundException("Trap", str(trap_id))

        try:
            if is_clearing_trap(trap.oid):
                self._resolve_existing_alarm(trap)
            else:
                self._create_or_skip_alarm(trap)

            self._trap_repo.mark_as_processed(trap_id)

        except Exception as e:
            self._trap_repo.mark_as_failed(trap_id, str(e))
            raise

    def _resolve_existing_alarm(self, trap) -> None:
        """Resuelve automáticamente la alarma activa asociada al mismo OLT y OID base."""
        # Buscar el OID "par" (clearing OIDs terminan en .2, activos en .1 generalmente)
        active_oid = trap.oid.rsplit('.', 1)[0] + '.1' if trap.oid.endswith('.2') else trap.oid
        alarm = self._alarm_repo.find_active_by_olt_and_oid(trap.olt_id, active_oid)
        if alarm:
            alarm.status = alarm.status.__class__.RESOLVED
            from datetime import datetime, timezone
            alarm.resolved_at = datetime.now(timezone.utc)
            alarm.notes = f"Auto-resuelto por trap de limpieza OID={trap.oid}"
            self._alarm_repo.update(alarm)

    def _create_or_skip_alarm(self, trap) -> None:
        """Crea nueva alarma solo si no existe una activa con el mismo OLT+OID."""
        existing = self._alarm_repo.find_active_by_olt_and_oid(trap.olt_id, trap.oid)
        if existing:
            # Ya hay una alarma activa del mismo tipo, no duplicar
            return

        severity = _SEV_MAP.get(trap.severity.value, AlarmSeverity.WARNING)
        # Descripción más explicativa para el usuario
        from apps.traps.domain.services.trap_mapper import (
            humanize_trap_type, humanize_varbinds, extract_alarm_meta
        )

        human_name = humanize_trap_type(trap.trap_type)
        vb_text = humanize_varbinds(trap.varbinds)
        meta = extract_alarm_meta(trap.oid, trap.varbinds)

        # construir líneas de detalle en orden preferido
        detail_keys = [
            'Cliente', 'Estado', 'Causa', 'Incidente asociado',
            'Impacto', 'Última medición', 'Número de afectados',
            'Acción recomendada'
        ]
        detail_lines = [f"{k}: {meta[k]}" for k in detail_keys if k in meta]
        if detail_lines:
            detail_text = " | ".join(detail_lines) + ". "
        else:
            detail_text = ""

        urgency = 'Alta' if severity in (AlarmSeverity.CRITICAL, AlarmSeverity.MAJOR) else 'Baja'

        description = (
            f"Problema: {human_name}. "
            f"Severidad: {severity.value}. "
            f"Urgencia: {urgency}. "
            f"{detail_text}"
            f"Origen: {trap.source_ip}. "
            f"OID: {trap.oid}. "
            f"Datos: {vb_text}"
        )

        alarm = AlarmEntity.from_trap(
            olt_id=trap.olt_id,
            trap_id=trap.id,
            title=f"[{severity.value.upper()}] {human_name}",
            description=description,
            severity=severity,
            source_ip=trap.source_ip,
            trap_oid=trap.oid,
        )
        self._alarm_repo.create(alarm)
