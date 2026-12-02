"""Модуль c сериализаторами"""

from rest_framework import serializers

from quiz.constants import CORRECT_ANSWER_MAX_LENGTH, MIN_OPTIONS_COUNT
from quiz.models import Category, Question, Quiz


class AnswerTextField(serializers.CharField):
    """Принимает ответы только в виде строк."""

    def to_internal_value(self, data: object) -> str:
        """Проверяет тип до преобразований DRF."""
        if not isinstance(data, str):
            self.fail('invalid')
        return super().to_internal_value(data)


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для категорий"""

    class Meta:
        """Поля категории в API."""

        model = Category
        fields = ('id', 'title')
        extra_kwargs = {'title': {'validators': []}}


class QuestionSerializer(serializers.ModelSerializer):
    """Сериализатор для вопросов"""

    quiz_id = serializers.IntegerField(min_value=1)
    category_id = serializers.IntegerField(min_value=1)
    category_details = CategorySerializer(source='category', read_only=True)
    options = serializers.ListField(
        child=AnswerTextField(trim_whitespace=False),
        min_length=MIN_OPTIONS_COUNT,
    )
    correct_answer = AnswerTextField(max_length=CORRECT_ANSWER_MAX_LENGTH, trim_whitespace=False)

    class Meta:
        """Поля вопроса и связанных сущностей."""

        model = Question
        fields = (
            'id', 'quiz_id', 'category_id', 'category_details', 'text', 'description',
            'options', 'correct_answer', 'explanation', 'difficulty',
        )


class QuizQuestionSerializer(QuestionSerializer):
    """Вопрос для прохождения квиза."""

    class Meta(QuestionSerializer.Meta):
        """Поля, доступные до ответа на вопрос."""

        fields = (
            'id', 'quiz_id', 'category_id', 'category_details', 'text',
            'description', 'options', 'difficulty',
        )


class AnswerSerializer(serializers.Serializer):
    """Входные данные проверки ответа."""

    answer = AnswerTextField()


class AnswerResultSerializer(serializers.Serializer):
    """Результат проверки ответа."""

    correct = serializers.BooleanField()


class QuizSerializer(serializers.ModelSerializer):
    """Сериализатор для квизов"""

    class Meta:
        """Поля квиза в API."""

        model = Quiz
        fields = '__all__'
