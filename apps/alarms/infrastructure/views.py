from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.alarms.infrastructure.repositories.django_alarm_repository import DjangoAlarmRepository
from apps.alarms.application.use_cases.alarm_use_cases import (
    ListAlarmsUseCase, GetAlarmUseCase,
    AcknowledgeAlarmUseCase, ResolveAlarmUseCase, GetAlarmSummaryUseCase
)
from apps.alarms.application.dtos.alarm_dto import AcknowledgeAlarmDTO, ResolveAlarmDTO
from apps.alarms.infrastructure.serializers.alarm_serializers import (
    AlarmResponseSerializer, AcknowledgeAlarmSerializer,
    ResolveAlarmSerializer, AlarmSummarySerializer
)


def _dto_to_dict(dto):
    return {
        'id': dto.id,
        'olt_id': dto.olt_id,
        'trap_id': dto.trap_id,
        'title': dto.title,
        'description': dto.description,
        'severity': dto.severity,
        'status': dto.status,
        'source_ip': dto.source_ip,
        'trap_oid': dto.trap_oid,
        'raised_at': dto.raised_at,
        'acknowledged_at': dto.acknowledged_at,
        'acknowledged_by_id': dto.acknowledged_by_id,
        'resolved_at': dto.resolved_at,
        'resolved_by_id': dto.resolved_by_id,
        'notes': dto.notes,
    }


class AlarmListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Listar alarmas",
        operation_description="Retorna alarmas con filtros opcionales por estado, severidad y OLT.",
        manual_parameters=[
            openapi.Parameter('status', openapi.IN_QUERY, type=openapi.TYPE_STRING,
                              enum=['active', 'acknowledged', 'resolved']),
            openapi.Parameter('severity', openapi.IN_QUERY, type=openapi.TYPE_STRING,
                              enum=['critical', 'major', 'minor', 'warning', 'informational']),
            openapi.Parameter('olt_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
        ],
        responses={200: AlarmResponseSerializer(many=True)},
        tags=['Alarmas']
    )
    def get(self, request):
        repo = DjangoAlarmRepository()
        alarms = ListAlarmsUseCase(repo).execute(
            status=request.query_params.get('status'),
            severity=request.query_params.get('severity'),
            olt_id=request.query_params.get('olt_id'),
        )
        return Response({
            'status': 'success',
            'count': len(alarms),
            'data': [_dto_to_dict(a) for a in alarms]
        })


class AlarmDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Obtener alarma",
        responses={200: AlarmResponseSerializer, 404: "No encontrada"},
        tags=['Alarmas']
    )
    def get(self, request, pk: int):
        repo = DjangoAlarmRepository()
        alarm = GetAlarmUseCase(repo).execute(pk)
        return Response({'status': 'success', 'data': _dto_to_dict(alarm)})


class AlarmAcknowledgeView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Reconocer alarma",
        operation_description="Marca la alarma como reconocida (acknowledged) por el usuario autenticado.",
        request_body=AcknowledgeAlarmSerializer,
        responses={200: AlarmResponseSerializer, 404: "No encontrada", 400: "Estado inválido"},
        tags=['Alarmas']
    )
    def post(self, request, pk: int):
        serializer = AcknowledgeAlarmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        repo = DjangoAlarmRepository()
        dto = AcknowledgeAlarmDTO(
            alarm_id=pk,
            user_id=request.user.pk,
            notes=serializer.validated_data.get('notes'),
        )
        result = AcknowledgeAlarmUseCase(repo).execute(dto)
        return Response({'status': 'success', 'message': 'Alarma reconocida.', 'data': _dto_to_dict(result)})


class AlarmResolveView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Resolver alarma",
        operation_description="Marca la alarma como resuelta por el usuario autenticado.",
        request_body=ResolveAlarmSerializer,
        responses={200: AlarmResponseSerializer, 404: "No encontrada", 400: "Estado inválido"},
        tags=['Alarmas']
    )
    def post(self, request, pk: int):
        serializer = ResolveAlarmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        repo = DjangoAlarmRepository()
        dto = ResolveAlarmDTO(
            alarm_id=pk,
            user_id=request.user.pk,
            notes=serializer.validated_data.get('notes'),
        )
        result = ResolveAlarmUseCase(repo).execute(dto)
        return Response({'status': 'success', 'message': 'Alarma resuelta.', 'data': _dto_to_dict(result)})


class AlarmSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Resumen de alarmas activas",
        operation_description="Retorna conteo de alarmas activas por severidad. Filtrable por OLT.",
        manual_parameters=[
            openapi.Parameter('olt_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
        ],
        responses={200: AlarmSummarySerializer},
        tags=['Alarmas']
    )
    def get(self, request):
        repo = DjangoAlarmRepository()
        olt_id = request.query_params.get('olt_id')
        summary = GetAlarmSummaryUseCase(repo).execute(
            olt_id=int(olt_id) if olt_id else None
        )
        return Response({
            'status': 'success',
            'data': {
                'total_active': summary.total_active,
                'critical': summary.critical,
                'major': summary.major,
                'minor': summary.minor,
                'warning': summary.warning,
                'informational': summary.informational,
            }
        })
