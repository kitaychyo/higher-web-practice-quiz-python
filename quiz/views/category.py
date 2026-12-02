"""Модуль с контроллерами для категорий."""

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from quiz.serializers import CategorySerializer
from quiz.services.category import CategoryService
from quiz.swagger import category_swagger
from quiz.views.base import ServiceView


class CategoryView(ServiceView):
    service = CategoryService()
    not_found_message = 'Категория не найдена.'


class CategoryListView(CategoryView):
    @category_swagger.list_categories
    def get(self, request: Request) -> Response:
        """Возвращает список категорий."""
        categories = self.service.list_categories()
        return Response(CategorySerializer(categories, many=True).data)

    @category_swagger.create_category
    def post(self, request: Request) -> Response:
        """Создаёт категорию."""
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = self.service.create_category(serializer.validated_data['title'])
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)


class CategoryDetailView(CategoryView):
    @category_swagger.get_category
    def get(self, request: Request, category_id: int) -> Response:
        """Возвращает категорию по идентификатору."""
        category = self.service.get_category(category_id)
        return Response(CategorySerializer(category).data)

    @category_swagger.update_category
    def put(self, request: Request, category_id: int) -> Response:
        """Обновляет название категории."""
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = self.service.update_category(category_id, serializer.validated_data)
        return Response(CategorySerializer(category).data)

    @category_swagger.delete_category
    def delete(self, request: Request, category_id: int) -> Response:
        """Удаляет категорию."""
        self.service.delete_category(category_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
