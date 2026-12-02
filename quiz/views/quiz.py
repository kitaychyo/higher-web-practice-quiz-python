"""Контроллеры для квизов."""

from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response

from quiz.models import Question, Quiz
from quiz.serializers import QuizQuestionSerializer, QuizSerializer
from quiz.services.question import QuestionService
from quiz.services.quiz import QuizService
from quiz.swagger import quiz_swagger
from quiz.views.base import ServiceView


class QuizView(ServiceView):
    queryset = Quiz.objects.none()
    serializer_class = QuizSerializer
    service = QuizService()

    not_found_message = 'Квиз не найден.'


class QuizListView(QuizView):
    def get(self, request: Request) -> Response:
        """Возвращает список квизов."""
        return Response(self.get_serializer(self.service.list_quizzes(), many=True).data)

    @quiz_swagger.create_quiz
    def post(self, request: Request) -> Response:
        """Создаёт квиз."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quiz = self.service.create_quiz(serializer.validated_data)
        return Response(self.get_serializer(quiz).data, status=status.HTTP_201_CREATED)


class QuizDetailView(QuizView):
    @quiz_swagger.quiz_not_found
    def get(self, request: Request, id: int) -> Response:
        """Возвращает квиз по идентификатору."""
        return Response(self.get_serializer(self.service.get_quiz(id)).data)

    @quiz_swagger.update_quiz
    def put(self, request: Request, id: int) -> Response:
        """Обновляет квиз."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quiz = self.service.update_quiz(id, serializer.validated_data)
        return Response(self.get_serializer(quiz).data)

    @quiz_swagger.quiz_not_found
    def delete(self, request: Request, id: int) -> Response:
        """Удаляет квиз."""
        self.service.delete_quiz(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class QuizByTitleView(ListAPIView):
    """Возвращает квизы с указанным названием."""

    serializer_class = QuizSerializer
    service = QuizService()

    def get_queryset(self) -> list[Quiz]:
        """Ищет квизы по части названия."""
        return self.service.get_quizes_by_title(self.kwargs['title'])


class QuizRandomQuestionView(QuizView):
    question_service = QuestionService()

    @quiz_swagger.random_question
    def get(self, request: Request, id: int) -> Response:
        """Возвращает случайный вопрос квиза."""
        try:
            question = self.question_service.random_question_from_quiz(id)
        except Question.DoesNotExist:
            raise NotFound('Вопросы для этого квиза не найдены.')
        return Response(QuizQuestionSerializer(question).data)
