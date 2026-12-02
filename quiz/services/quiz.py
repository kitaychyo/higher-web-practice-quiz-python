"""Модуль с реализацией сервиса квизов."""

from quiz.dao import AbstractQuizService
from quiz.models import Quiz


class QuizService(AbstractQuizService):
    """Реализация сервиса для квизов."""

    def list_quizzes(self) -> list[Quiz]:
        """Возвращает все квизы."""
        return list(Quiz.objects.all())

    def get_quiz(self, quiz_id: int) -> Quiz:
        """Возвращает квиз по идентификатору."""
        return Quiz.objects.get(pk=quiz_id)

    def get_quizes_by_title(self, title: str) -> list[Quiz]:
        """Ищет квизы по части названия без учёта регистра."""
        return list(Quiz.objects.filter(title__icontains=title.strip()))

    def create_quiz(self, data: dict) -> Quiz:
        """Проверяет данные и создаёт квиз."""
        quiz = Quiz(**data)
        quiz.title = quiz.title.strip()
        quiz.full_clean()
        quiz.save()
        return quiz

    def update_quiz(self, quiz_id: int, data: dict) -> Quiz:
        """Проверяет и обновляет поля квиза."""
        quiz = self.get_quiz(quiz_id)
        quiz.title = data.get('title', quiz.title).strip()
        quiz.description = data.get('description', quiz.description)
        quiz.full_clean()
        quiz.save()
        return quiz

    def delete_quiz(self, quiz_id: int) -> None:
        """Удаляет квиз."""
        self.get_quiz(quiz_id).delete()
