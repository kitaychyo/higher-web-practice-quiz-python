"""Описания Swagger для API категорий."""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from quiz.serializers import CategorySerializer


category_id_parameter = openapi.Parameter(
    'category_id', openapi.IN_PATH, type=openapi.TYPE_INTEGER, required=True,
)

list_categories = swagger_auto_schema(responses={200: CategorySerializer(many=True)})

create_category = swagger_auto_schema(
    request_body=CategorySerializer,
    responses={201: CategorySerializer, 400: 'Ошибка валидации'},
)

get_category = swagger_auto_schema(
    manual_parameters=[category_id_parameter],
    responses={200: CategorySerializer, 404: 'Категория не найдена'},
)

update_category = swagger_auto_schema(
    manual_parameters=[category_id_parameter],
    request_body=CategorySerializer,
    responses={200: CategorySerializer, 400: 'Ошибка валидации', 404: 'Категория не найдена'},
)

delete_category = swagger_auto_schema(
    manual_parameters=[category_id_parameter],
    responses={204: 'Категория удалена', 404: 'Категория не найдена'},
)
