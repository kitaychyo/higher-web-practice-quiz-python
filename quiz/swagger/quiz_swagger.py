"""Дополнительные ответы Swagger для API квизов."""

from drf_yasg.utils import swagger_auto_schema

from quiz.serializers import QuizQuestionSerializer


create_quiz = swagger_auto_schema(responses={400: 'Ошибка валидации'})
quiz_not_found = swagger_auto_schema(responses={404: 'Квиз не найден'})
update_quiz = swagger_auto_schema(responses={400: 'Ошибка валидации', 404: 'Квиз не найден'})
random_question = swagger_auto_schema(
    responses={200: QuizQuestionSerializer, 404: 'Вопросы для этого квиза не найдены'},
)
