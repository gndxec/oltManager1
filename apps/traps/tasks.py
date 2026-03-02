"""
Tareas Celery para procesamiento asíncrono de traps.
El flujo es:
  1. API recibe trap → guarda en BD → llama a process_trap_task.delay(trap_id)
  2. Celery worker toma la tarea → ejecuta ProcessTrapUseCase → crea/resuelve alarma
"""
import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name='traps.process_trap',
)
def process_trap_task(self, trap_id: int) -> dict:
    """
    Procesa un trap persistido: crea o resuelve la alarma correspondiente.
    Se reintenta hasta 3 veces con 30s de espera si falla.
    """
    from apps.traps.infrastructure.repositories.django_trap_repository import DjangoTrapRepository
    from apps.alarms.infrastructure.repositories.django_alarm_repository import DjangoAlarmRepository
    from apps.traps.application.use_cases.process_trap import ProcessTrapUseCase

    logger.info(f"[Celery] Procesando trap ID={trap_id}")
    try:
        use_case = ProcessTrapUseCase(
            trap_repo=DjangoTrapRepository(),
            alarm_repo=DjangoAlarmRepository(),
        )
        use_case.execute(trap_id)
        logger.info(f"[Celery] Trap ID={trap_id} procesado exitosamente.")
        return {"status": "ok", "trap_id": trap_id}

    except Exception as exc:
        logger.error(f"[Celery] Error procesando trap ID={trap_id}: {exc}")
        raise self.retry(exc=exc)


@shared_task(name='traps.reprocess_failed_traps')
def reprocess_failed_traps_task() -> dict:
    """
    Tarea periódica (beat): reprocesa traps que fallaron previamente.
    Útil como safety net por si se cayó el worker.
    """
    from apps.traps.infrastructure.repositories.django_trap_repository import DjangoTrapRepository
    from apps.alarms.infrastructure.repositories.django_alarm_repository import DjangoAlarmRepository
    from apps.traps.application.use_cases.process_trap import ProcessTrapUseCase
    from apps.traps.infrastructure.models.trap_model import TrapModel

    failed_ids = list(
        TrapModel.objects.filter(
            processed=False,
            processing_error__isnull=False
        ).values_list('id', flat=True)[:20]
    )

    logger.info(f"[Beat] Re-procesando {len(failed_ids)} traps fallidos.")
    for trap_id in failed_ids:
        process_trap_task.delay(trap_id)

    return {"requeued": len(failed_ids)}
