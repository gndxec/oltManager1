from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.olts.infrastructure.repositories.django_olt_repository import DjangoOltRepository
from apps.olts.application.use_cases.olt_use_cases import (
    CreateOltUseCase, ListOltsUseCase, GetOltUseCase, UpdateOltUseCase, DeleteOltUseCase
)
from apps.olts.application.dtos.olt_dto import CreateOltDTO, UpdateOltDTO
from apps.olts.infrastructure.serializers.olt_serializers import (
    CreateOltSerializer, UpdateOltSerializer, OltResponseSerializer
)


def _olt_dto_to_dict(dto):
    return {
        'id': dto.id,
        'name': dto.name,
        'ip_address': dto.ip_address,
        'snmp_port': dto.snmp_port,
        'ssh_port': dto.ssh_port,
        'is_active': dto.is_active,
        'registered_at': dto.registered_at,
        'created_by_id': dto.created_by_id,
    }


class OltListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Listar OLTs",
        operation_description="Retorna la lista de todas las OLTs registradas.",
        responses={200: OltResponseSerializer(many=True)},
        tags=['OLTs']
    )
    def get(self, request):
        repo = DjangoOltRepository()
        use_case = ListOltsUseCase(repo)
        olts = use_case.execute()
        return Response({
            'status': 'success',
            'count': len(olts),
            'data': [_olt_dto_to_dict(o) for o in olts]
        })

    @swagger_auto_schema(
        operation_summary="Registrar OLT",
        operation_description="Registra una nueva OLT en el sistema.",
        request_body=CreateOltSerializer,
        responses={
            201: OltResponseSerializer,
            400: "Datos inválidos",
            409: "OLT ya existe",
        },
        tags=['OLTs']
    )
    def post(self, request):
        serializer = CreateOltSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        repo = DjangoOltRepository()
        use_case = CreateOltUseCase(repo)
        dto = CreateOltDTO(
            name=data['name'],
            ip_address=data['ip_address'],
            password=data['password'],
            snmp_port=data['snmp_port'],
            ssh_port=data['ssh_port'],
            created_by_id=request.user.pk,
        )
        result = use_case.execute(dto)
        return Response({
            'status': 'success',
            'message': 'OLT registrada exitosamente.',
            'data': _olt_dto_to_dict(result)
        }, status=status.HTTP_201_CREATED)


class OltDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Obtener OLT",
        operation_description="Retorna los detalles de una OLT por su ID.",
        responses={200: OltResponseSerializer, 404: "OLT no encontrada"},
        tags=['OLTs']
    )
    def get(self, request, pk):
        repo = DjangoOltRepository()
        result = GetOltUseCase(repo).execute(pk)
        return Response({'status': 'success', 'data': _olt_dto_to_dict(result)})

    @swagger_auto_schema(
        operation_summary="Actualizar OLT",
        operation_description="Actualiza parcialmente los datos de una OLT.",
        request_body=UpdateOltSerializer,
        responses={200: OltResponseSerializer, 404: "OLT no encontrada"},
        tags=['OLTs']
    )
    def patch(self, request, pk):
        serializer = UpdateOltSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        repo = DjangoOltRepository()
        dto = UpdateOltDTO(olt_id=pk, **data)
        result = UpdateOltUseCase(repo).execute(dto)
        return Response({
            'status': 'success',
            'message': 'OLT actualizada exitosamente.',
            'data': _olt_dto_to_dict(result)
        })

    @swagger_auto_schema(
        operation_summary="Eliminar OLT",
        operation_description="Elimina una OLT del sistema.",
        responses={204: "OLT eliminada", 404: "OLT no encontrada"},
        tags=['OLTs']
    )
    def delete(self, request, pk):
        repo = DjangoOltRepository()
        DeleteOltUseCase(repo).execute(pk)
        return Response({'status': 'success', 'message': 'OLT eliminada.'}, status=status.HTTP_204_NO_CONTENT)
