"""Дополнительные ответы Swagger для API вопросов."""

from drf_yasg.utils import swagger_auto_schema

from quiz.serializers import AnswerResultSerializer


create_question = swagger_auto_schema(responses={400: 'Ошибка валидации'})
question_not_found = swagger_auto_schema(responses={404: 'Вопрос не найден'})
update_question = swagger_auto_schema(responses={400: 'Ошибка валидации', 404: 'Вопрос не найден'})
check_answer = swagger_auto_schema(
    responses={200: AnswerResultSerializer, 400: 'Ошибка валидации', 404: 'Вопрос не найден'},
)
