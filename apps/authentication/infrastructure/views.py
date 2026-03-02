from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.authentication.infrastructure.repositories.django_user_repository import DjangoUserRepository
from apps.authentication.application.use_cases.register_user import RegisterUserUseCase
from apps.authentication.application.dtos.register_dto import RegisterUserDTO
from apps.authentication.infrastructure.serializers.auth_serializers import (
    RegisterSerializer, LoginSerializer, TokenResponseSerializer, RegisterResponseSerializer
)
from shared.exceptions import UnauthorizedException


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Registrar nuevo usuario",
        operation_description="Crea un nuevo usuario en el sistema.",
        request_body=RegisterSerializer,
        responses={
            201: RegisterResponseSerializer,
            400: "Datos inválidos",
            409: "Usuario ya existe",
        },
        tags=['Autenticación']
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        repo = DjangoUserRepository()
        use_case = RegisterUserUseCase(repo)

        dto = RegisterUserDTO(
            username=data['username'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            password=data['password'],
        )
        result = use_case.execute(dto)

        return Response({
            'status': 'success',
            'message': 'Usuario registrado exitosamente.',
            'data': {
                'id': result.id,
                'username': result.username,
                'email': result.email,
                'first_name': result.first_name,
                'last_name': result.last_name,
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Iniciar sesión",
        operation_description="Autentica al usuario y retorna tokens JWT.",
        request_body=LoginSerializer,
        responses={
            200: TokenResponseSerializer,
            401: "Credenciales inválidas",
        },
        tags=['Autenticación']
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )

        if not user or not user.is_active:
            raise UnauthorizedException("Credenciales inválidas o usuario inactivo.")

        refresh = RefreshToken.for_user(user)

        return Response({
            'status': 'success',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {
                    'id': user.pk,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                }
            }
        })


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Refrescar token de acceso",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'refresh': openapi.Schema(type=openapi.TYPE_STRING)},
        ),
        responses={200: "Nuevo access token"},
        tags=['Autenticación']
    )
    def post(self, request):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({'status': 'error', 'message': 'refresh token requerido.'}, status=400)
        try:
            token = RefreshToken(refresh_token)
            return Response({'status': 'success', 'data': {'access': str(token.access_token)}})
        except Exception:
            raise UnauthorizedException("Token de refresco inválido o expirado.")
