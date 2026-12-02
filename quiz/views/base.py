"""Общая обработка ошибок сервисного слоя."""

from django.core.exceptions import ObjectDoesNotExist, ValidationError as ModelValidationError
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response


class ServiceView(GenericAPIView):
    not_found_message = 'Объект не найден.'

    def handle_exception(self, exc: Exception) -> Response:
        """Преобразует ошибки моделей в ответы HTTP 400 и 404."""
        if isinstance(exc, ObjectDoesNotExist):
            exc = NotFound(self.not_found_message)
        if isinstance(exc, ModelValidationError):
            errors = exc.message_dict if hasattr(exc, 'error_dict') else exc.messages
            exc = ValidationError(errors)
        return super().handle_exception(exc)
