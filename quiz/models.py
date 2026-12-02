from django.core.exceptions import ValidationError
from django.db import models

from .constants import (
    CATEGORY_TITLE_MAX_LENGTH,
    CORRECT_ANSWER_MAX_LENGTH,
    DESCRIPTION_MAX_LENGTH,
    DIFFICULTY_MAX_LENGTH,
    EXPLANATION_MAX_LENGTH,
    MIN_OPTIONS_COUNT,
    QUESTION_TEXT_MAX_LENGTH,
    QUIZ_TITLE_MAX_LENGTH,
)


class Category(models.Model):
    """Модель категории вопросов"""

    title = models.CharField(
        'Название',
        max_length=CATEGORY_TITLE_MAX_LENGTH,
        unique=True,
    )

    class Meta:
        """Настройки отображения категорий."""

        verbose_name = 'категория'
        verbose_name_plural = 'Категории'
        ordering = ('title',)

    def __str__(self) -> str:
        """Возвращает название категории."""
        return self.title


class Quiz(models.Model):
    """Модель квиза"""

    title = models.CharField(
        'Название',
        max_length=QUIZ_TITLE_MAX_LENGTH,
    )
    description = models.TextField(
        'Описание',
        max_length=DESCRIPTION_MAX_LENGTH,
        blank=True,
    )

    class Meta:
        """Настройки отображения квизов."""

        verbose_name = 'квиз'
        verbose_name_plural = 'Квизы'
        ordering = ('title',)

    def __str__(self) -> str:
        """Возвращает название квиза."""
        return self.title


class Question(models.Model):
    """Модель вопроса"""

    class Difficulty(models.TextChoices):
        """Варианты сложностей для вопросов"""

        EASY = 'easy', 'Лёгкий'
        MEDIUM = 'medium', 'Средний'
        HARD = 'hard', 'Сложный'

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Квиз',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Категория',
    )
    text = models.TextField(
        'Текст вопроса',
        max_length=QUESTION_TEXT_MAX_LENGTH,
    )
    description = models.TextField(
        'Описание',
        max_length=DESCRIPTION_MAX_LENGTH,
        blank=True,
    )
    options = models.JSONField(
        'Варианты ответа',
        help_text='Список из двух и более вариантов, например: ["Да", "Нет"]',
    )
    correct_answer = models.CharField(
        'Правильный ответ',
        max_length=CORRECT_ANSWER_MAX_LENGTH,
    )
    explanation = models.TextField(
        'Объяснение',
        max_length=EXPLANATION_MAX_LENGTH,
        blank=True,
    )
    difficulty = models.CharField(
        'Сложность',
        max_length=DIFFICULTY_MAX_LENGTH,
        choices=Difficulty.choices,
    )

    class Meta:
        """Настройки отображения вопросов."""

        verbose_name = 'вопрос'
        verbose_name_plural = 'Вопросы'
        ordering = ('quiz', 'category', 'id')

    def __str__(self) -> str:
        """Возвращает начало текста вопроса."""
        return self.text[:50]

    def clean(self) -> None:
        """Проверяет варианты ответа и наличие среди них правильного."""
        super().clean()
        if not isinstance(self.options, list):
            raise ValidationError(
                {'options': 'Варианты ответа должны быть списком.'}
            )
        if len(self.options) < MIN_OPTIONS_COUNT:
            raise ValidationError(
                {'options': f'Нужно минимум {MIN_OPTIONS_COUNT} варианта ответа.'}
            )
        if any(not isinstance(option, str) or not option.strip() for option in self.options):
            raise ValidationError({'options': 'Каждый вариант ответа должен быть непустой строкой.'})
        if self.correct_answer not in self.options:
            raise ValidationError(
                {'correct_answer': 'Правильный ответ должен быть среди вариантов.'}
            )
