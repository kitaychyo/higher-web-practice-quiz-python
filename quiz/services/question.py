"""Модуль с реализацией сервиса вопросов."""

from django.db.models import QuerySet

from quiz.dao import AbstractQuestionService
from quiz.models import Question


class QuestionService(AbstractQuestionService):
    """Реализация сервиса для вопросов."""

    UPDATABLE_FIELDS = (
        'quiz_id', 'category_id', 'text', 'description', 'options',
        'correct_answer', 'explanation', 'difficulty',
    )

    @staticmethod
    def _questions() -> QuerySet[Question]:
        """Загружает категории вместе с вопросами для сериализации."""
        return Question.objects.select_related('category')

    def list_questions(self) -> list[Question]:
        """Возвращает все вопросы."""
        return list(self._questions())

    def get_question(self, question_id: int) -> Question:
        """Возвращает вопрос по идентификатору."""
        return self._questions().get(pk=question_id)

    def get_questions_by_text(self, text: str) -> list[Question]:
        """Ищет вопросы по фрагменту текста без учёта регистра."""
        return list(self._questions().filter(text__icontains=text.strip()))

    def get_questions_for_quiz(self, quiz_id: int) -> list[Question]:
        """Возвращает вопросы указанного квиза."""
        return list(self._questions().filter(quiz_id=quiz_id))

    def create_question(self, quiz_id: int, data: dict) -> Question:
        """Проверяет данные и создаёт вопрос в квизе."""
        question = Question(**data, quiz_id=quiz_id)
        question.full_clean()
        question.save()
        return question

    def update_question(self, question_id: int, data: dict) -> Question:
        """Проверяет и обновляет поля вопроса."""
        question = self.get_question(question_id)
        for field in self.UPDATABLE_FIELDS:
            if field in data:
                setattr(question, field, data[field])
        question.full_clean()
        question.save()
        return question

    def delete_question(self, question_id: int) -> None:
        """Удаляет вопрос."""
        self.get_question(question_id).delete()

    def check_answer(self, question_id: int, answer: str) -> bool:
        """Сравнивает ответы без учёта регистра и краевых пробелов."""
        question = self.get_question(question_id)
        return question.correct_answer.strip().casefold() == answer.strip().casefold()

    def random_question_from_quiz(self, quiz_id: int) -> Question:
        """Возвращает случайный вопрос указанного квиза."""
        question = self._questions().filter(quiz_id=quiz_id).order_by('?').first()
        if question is None:
            raise Question.DoesNotExist
        return question
