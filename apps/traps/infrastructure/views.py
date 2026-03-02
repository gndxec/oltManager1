import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.traps.infrastructure.repositories.django_trap_repository import DjangoTrapRepository
from apps.olts.infrastructure.repositories.django_olt_repository import DjangoOltRepository
from apps.traps.application.use_cases.ingest_trap import IngestTrapUseCase
from apps.traps.application.dtos.trap_dto import IngestTrapDTO
from apps.traps.infrastructure.serializers.trap_serializers import (
    IngestTrapSerializer, TrapResponseSerializer
)
from apps.traps.tasks import process_trap_task


def _dto_to_dict(dto):
    return {
        'id': dto.id,
        'olt_id': dto.olt_id,
        'source_ip': dto.source_ip,
        'oid': dto.oid,
        'trap_type': dto.trap_type,
        'severity': dto.severity,
        'varbinds': dto.varbinds,
        'received_at': dto.received_at,
        'processed': dto.processed,
        'processing_error': dto.processing_error,
    }


class TrapIngestView(APIView):
    """
    Endpoint para recibir traps desde el listener SNMP o integraciones externas.
    Guarda el trap y encola el procesamiento asíncrono en Celery.
    """
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Ingresar SNMP Trap",
        operation_description=(
            "Recibe un trap SNMP, lo persiste y encola su procesamiento asíncrono "
            "para generar o resolver alarmas. Invocado por el Trap Listener."
        ),
        request_body=IngestTrapSerializer,
        responses={
            201: TrapResponseSerializer,
            400: "Datos inválidos",
            404: "OLT no encontrada para esa IP",
        },
        tags=['Traps']
    )
    def post(self, request):
        serializer = IngestTrapSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        trap_repo = DjangoTrapRepository()
        olt_repo = DjangoOltRepository()
        use_case = IngestTrapUseCase(trap_repo=trap_repo, olt_repo=olt_repo)

        dto = IngestTrapDTO(
            source_ip=data['source_ip'],
            oid=data['oid'],
            varbinds=data['varbinds'],
            raw_data=data.get('raw_data', json.dumps(data['varbinds'])),
        )
        result = use_case.execute(dto)

        # Encolar procesamiento asíncrono
        process_trap_task.delay(result.id)

        return Response({
            'status': 'success',
            'message': 'Trap recibido y encolado para procesamiento.',
            'data': _dto_to_dict(result),
        }, status=status.HTTP_201_CREATED)


class TrapListByOltView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Listar traps por OLT",
        operation_description="Retorna los últimos 100 traps de una OLT específica.",
        responses={200: TrapResponseSerializer(many=True)},
        tags=['Traps']
    )
    def get(self, request, olt_id: int):
        repo = DjangoTrapRepository()
        traps = repo.find_by_olt(olt_id)
        return Response({
            'status': 'success',
            'count': len(traps),
            'data': [_dto_to_dict(t) for t in
                     [self._trap_to_dto(t) for t in traps]]
        })

    @staticmethod
    def _trap_to_dto(trap):
        from apps.traps.application.dtos.trap_dto import TrapResponseDTO
        return TrapResponseDTO(
            id=trap.id,
            olt_id=trap.olt_id,
            source_ip=trap.source_ip,
            oid=trap.oid,
            trap_type=trap.trap_type,
            severity=trap.severity.value,
            varbinds=trap.varbinds,
            received_at=trap.received_at,
            processed=trap.processed,
            processing_error=trap.processing_error,
        )
