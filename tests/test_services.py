import pytest
from django.core.exceptions import ValidationError
from django.db import connection
from django.test.utils import CaptureQueriesContext

from quiz.models import Category, Question, Quiz
from quiz.serializers import QuestionSerializer
from quiz.services.category import CategoryService
from quiz.services.question import QuestionService
from quiz.services.quiz import QuizService


@pytest.mark.django_db
class TestCategoryService:
    def setup_method(self) -> None:
        """Подготавливает сервис"""

        self.service = CategoryService()

    def test_create_and_get_category(self) -> None:
        """Тест создания и получения категории"""

        category = self.service.create_category('Science')
        fetched = self.service.get_category(category.id)
        assert fetched.title == 'Science'
        assert self.service.list_categories() == [category]

    def test_update_category(self) -> None:
        """Тест обновления категории"""

        category = Category.objects.create(title='Old')
        updated = self.service.update_category(category.id, {'title': 'New'})
        assert updated.title == 'New'

    def test_delete_category(self) -> None:
        """Тест удаления категории"""

        category = Category.objects.create(title='Temp')
        self.service.delete_category(category.id)
        assert Category.objects.count() == 0

    def test_duplicate_category(self) -> None:
        """Отклоняет повторное название при создании и обновлении."""
        self.service.create_category('Science')
        other = self.service.create_category('History')
        with pytest.raises(ValidationError, match='title'):
            self.service.create_category(' Science ')
        with pytest.raises(ValidationError, match='title'):
            self.service.update_category(other.id, {'title': 'Science'})
        assert self.service.get_category(other.id).title == 'History'


@pytest.mark.django_db
def test_quiz_service() -> None:
    """Проверяет все операции сервиса квизов и валидацию."""
    service = QuizService()
    with pytest.raises(ValidationError, match='title'):
        service.create_quiz({'title': '  '})
    quiz = service.create_quiz({'title': 'World History'})
    assert service.list_quizzes() == [quiz]
    assert service.get_quiz(quiz.pk) == quiz
    assert service.get_quizes_by_title('HIST') == [quiz]
    assert service.get_quizes_by_title('nonsense') == []
    assert service.update_quiz(quiz.pk, {'description': 'Ancient history'}).description == 'Ancient history'
    service.delete_quiz(quiz.pk)
    with pytest.raises(Quiz.DoesNotExist):
        service.get_quiz(quiz.pk)


@pytest.mark.django_db
def test_question_service() -> None:
    """Проверяет операции сервиса и загрузку связанных категорий."""
    service = QuestionService()
    category = CategoryService().create_category('Geography')
    quiz = QuizService().create_quiz({'title': 'Capitals'})
    other_quiz = QuizService().create_quiz({'title': 'Other'})
    data = {
        'category_id': category.pk,
        'text': 'Capital of Italy?',
        'options': ['Rome', 'Paris'],
        'correct_answer': 'Rome',
        'difficulty': 'medium',
    }
    with pytest.raises(ValidationError, match='options'):
        service.create_question(quiz.pk, {**data, 'options': ['Rome', 2]})
    question = service.create_question(quiz.pk, data)
    other = service.create_question(other_quiz.pk, {**data, 'text': 'Another question'})
    with CaptureQueriesContext(connection) as queries:
        questions = service.list_questions()
        assert all(item['category_details']['id'] == category.pk for item in QuestionSerializer(
            questions, many=True,
        ).data)
    assert len(queries) == 1
    assert set(questions) == {question, other}
    assert service.get_question(question.pk) == question
    assert service.get_questions_for_quiz(quiz.pk) == [question]
    assert service.get_questions_by_text('ITALY') == [question]
    assert service.random_question_from_quiz(quiz.pk) == question
    assert service.check_answer(question.pk, ' RoME ')
    assert not service.check_answer(question.pk, 'Paris')
    assert service.update_question(question.pk, {'difficulty': 'hard'}).difficulty == 'hard'
    service.delete_question(question.pk)
    with pytest.raises(Question.DoesNotExist):
        service.random_question_from_quiz(quiz.pk)
    assert service.list_questions() == [other]
