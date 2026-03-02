from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class DomainException(Exception):
    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundException(DomainException):
    def __init__(self, resource: str, identifier: str = ""):
        super().__init__(
            message=f"{resource} no encontrado: {identifier}",
            code="NOT_FOUND"
        )


class AlreadyExistsException(DomainException):
    def __init__(self, resource: str, field: str = ""):
        super().__init__(
            message=f"{resource} ya existe con {field}",
            code="ALREADY_EXISTS"
        )


class UnauthorizedException(DomainException):
    def __init__(self, message: str = "No autorizado"):
        super().__init__(message=message, code="UNAUTHORIZED")


def custom_exception_handler(exc, context):
    if isinstance(exc, DomainException):
        status_map = {
            "NOT_FOUND": status.HTTP_404_NOT_FOUND,
            "ALREADY_EXISTS": status.HTTP_409_CONFLICT,
            "UNAUTHORIZED": status.HTTP_401_UNAUTHORIZED,
        }
        http_status = status_map.get(exc.code, status.HTTP_400_BAD_REQUEST)
        return Response({
            'status': 'error',
            'code': exc.code,
            'message': exc.message,
        }, status=http_status)

    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            'status': 'error',
            'code': 'VALIDATION_ERROR',
            'message': response.data,
        }
    return response
