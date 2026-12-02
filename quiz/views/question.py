"""Контроллеры для вопросов."""

from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response

from quiz.models import Question
from quiz.serializers import AnswerResultSerializer, AnswerSerializer, QuestionSerializer
from quiz.services.question import QuestionService
from quiz.swagger import question_swagger
from quiz.views.base import ServiceView


class QuestionView(ServiceView):
    queryset = Question.objects.none()
    serializer_class = QuestionSerializer
    service = QuestionService()
    not_found_message = 'Вопрос не найден.'


class QuestionListView(QuestionView):
    def get(self, request: Request) -> Response:
        """Возвращает список вопросов."""
        questions = self.service.list_questions()
        return Response(self.get_serializer(questions, many=True).data)

    @question_swagger.create_question
    def post(self, request: Request) -> Response:
        """Создаёт вопрос в квизе."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        question = self.service.create_question(data.pop('quiz_id'), data)
        return Response(self.get_serializer(question).data, status=status.HTTP_201_CREATED)


class QuestionDetailView(QuestionView):
    @question_swagger.question_not_found
    def get(self, request: Request, id: int) -> Response:
        """Возвращает вопрос по идентификатору."""
        return Response(self.get_serializer(self.service.get_question(id)).data)

    @question_swagger.update_question
    def put(self, request: Request, id: int) -> Response:
        """Обновляет вопрос и проверяет варианты ответа."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = self.service.update_question(id, serializer.validated_data)
        return Response(self.get_serializer(question).data)

    @question_swagger.question_not_found
    def delete(self, request: Request, id: int) -> Response:
        """Удаляет вопрос."""
        self.service.delete_question(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class QuestionByTextView(ListAPIView):
    """Ищет вопросы по фрагменту текста."""

    serializer_class = QuestionSerializer
    service = QuestionService()

    def get_queryset(self) -> list[Question]:
        """Возвращает результаты поиска."""
        return self.service.get_questions_by_text(self.kwargs['query'])


class QuestionCheckView(QuestionView):
    serializer_class = AnswerSerializer

    @question_swagger.check_answer
    def post(self, request: Request, id: int) -> Response:
        """Проверяет ответ игрока."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        correct = self.service.check_answer(id, serializer.validated_data['answer'])
        return Response(AnswerResultSerializer({'correct': correct}).data)
