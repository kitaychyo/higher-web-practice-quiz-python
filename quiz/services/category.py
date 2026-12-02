"""Модуль с реализацией сервиса категорий."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from quiz.dao import AbstractCategoryService
from quiz.models import Category


class CategoryService(AbstractCategoryService):
    """Реализация сервиса для категорий."""

    def list_categories(self) -> list[Category]:
        """Возвращает все категории."""
        return list(Category.objects.all())

    def get_category(self, category_id: int) -> Category:
        """Возвращает категорию по идентификатору."""
        return Category.objects.get(pk=category_id)

    def create_category(self, title: str) -> Category:
        """Создаёт категорию с уникальным названием."""
        category = Category(title=title.strip())
        self._save(category)
        return category

    def update_category(self, category_id: int, data: dict) -> Category:
        """Обновляет название категории."""
        category = self.get_category(category_id)
        category.title = data['title'].strip()
        self._save(category)
        return category

    def delete_category(self, category_id: int) -> None:
        """Удаляет категорию."""
        self.get_category(category_id).delete()

    @staticmethod
    def _save(category: Category) -> None:
        """Проверяет и сохраняет категорию, включая конкурентные записи."""
        category.full_clean()
        try:
            with transaction.atomic():
                category.save()
        except IntegrityError:
            if Category.objects.filter(title=category.title).exclude(pk=category.pk).exists():
                raise ValidationError({'title': 'Такое название категории уже занято.'})
            raise
