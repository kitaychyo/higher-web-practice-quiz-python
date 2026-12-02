import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse


@pytest.mark.django_db
class TestCategoryAPI:
    def test_create_and_get_category(self, client: Client) -> None:
        """Тест создания и получения категории"""

        create_url = reverse('category-list')
        response = client.post(
            create_url,
            {'title': 'History'},
            content_type='application/json'
        )
        assert response.status_code == 201

        get_url = reverse('category-get-by-id', kwargs={'category_id': response.json()['id']})
        response = client.get(get_url)
        assert response.status_code == 200
        assert response.json()['title'] == 'History'
        assert client.get(create_url).json() == [response.json()]

@pytest.mark.django_db
def test_category_changes_and_validation(client: Client) -> None:
    """Проверяет исправленный URL, обновление, дубли и удаление."""
    url = '/api/category'
    assert reverse('category-list') == url
    created = client.post(url, {'title': 'Science'}, content_type='application/json')
    assert created.status_code == 201
    detail = f"{url}/{created.json()['id']}"
    other = client.post(url, {'title': 'History'}, content_type='application/json')
    assert other.status_code == 201
    for title in (' Science ', ' ', 'a' * 101):
        response = client.post(url, {'title': title}, content_type='application/json')
        assert response.status_code == 400
        assert 'title' in response.json()
    assert client.put(detail, {'title': 'History'}, content_type='application/json').status_code == 400
    assert client.put(detail, {'title': 'Science'}, content_type='application/json').status_code == 200
    updated = client.put(detail, {'title': 'Biology'}, content_type='application/json')
    assert updated.json()['title'] == 'Biology'
    assert client.delete(detail).status_code == 204
    assert client.get(detail).status_code == 404


@pytest.mark.django_db
def test_quiz_crud_and_title_search(client: Client) -> None:
    """Проверяет CRUD квизов, валидацию и поиск по фрагменту."""
    url = '/api/quiz'
    assert client.get(url).json() == []
    for data in ({}, {'title': 'x' * 201}, {'title': 'Quiz', 'description': 'x' * 501}):
        assert client.post(url, data, content_type='application/json').status_code == 400
    created = client.post(url, {'title': 'World History'}, content_type='application/json')
    assert created.status_code == 201
    quiz = created.json()
    detail = f"{url}/{quiz['id']}"
    assert client.get(url).json() == [quiz]
    assert client.get(detail).json() == quiz
    assert client.get(f'{url}/by_title/HIST').json() == [quiz]
    assert client.get(f'{url}/by_title/unknown').json() == []
    assert client.get(f'{detail}/random_question').status_code == 404
    updated = client.put(detail, {'title': 'World Geography'}, content_type='application/json')
    assert updated.json()['title'] == 'World Geography'
    assert client.delete(detail).status_code == 204
    assert client.get(detail).status_code == 404


@pytest.fixture
def question_payload(client: Client) -> dict:
    """Создаёт категорию и квиз для запросов с вопросами."""
    quiz = client.post('/api/quiz', {'title': 'Geography'}, content_type='application/json').json()
    category = client.post('/api/category', {'title': 'Capitals'}, content_type='application/json').json()
    return {
        'quiz_id': quiz['id'],
        'category_id': category['id'],
        'text': 'Capital of Italy?',
        'options': ['Rome', 'Paris'],
        'correct_answer': 'Rome',
        'explanation': 'Rome is the capital of Italy.',
        'difficulty': 'easy',
    }


@pytest.mark.django_db
def test_question_crud_search_check_and_random(client: Client, question_payload: dict) -> None:
    """Проверяет семь операций с вопросами и выдачу случайного вопроса."""
    url = '/api/question'
    created = client.post(url, question_payload, content_type='application/json')
    assert created.status_code == 201, created.json()
    question = created.json()
    detail = f"{url}/{question['id']}"
    assert question['category_details'] == {'id': question_payload['category_id'], 'title': 'Capitals'}
    assert client.get(url).json() == [question]
    assert client.get(detail).json() == question
    assert client.get(f'{url}/by_text/ITALY').json() == [question]
    assert client.get(f'{url}/by_text/Spain').json() == []
    for answer, expected in (('  rOmE ', True), ('Paris', False)):
        response = client.post(f'{detail}/check', {'answer': answer}, content_type='application/json')
        assert response.json() == {'correct': expected}
    for answer in (' ', 12):
        response = client.post(f'{detail}/check', {'answer': answer}, content_type='application/json')
        assert response.status_code == 400
    random_question = client.get(f"/api/quiz/{question_payload['quiz_id']}/random_question").json()
    assert random_question['id'] == question['id']
    assert {'correct_answer', 'explanation'}.isdisjoint(random_question)
    updated = client.put(detail, {**question_payload, 'difficulty': 'hard'}, content_type='application/json')
    assert updated.json()['difficulty'] == 'hard'
    assert client.delete(detail).status_code == 204
    assert client.get(detail).status_code == 404
    assert client.post(f'{detail}/check', {'answer': 'Rome'}, content_type='application/json').status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize(
    ('field', 'value', 'error'),
    [
        ('text', 'x' * 501, 'text'),
        ('description', 'x' * 501, 'description'),
        ('explanation', 'x' * 251, 'explanation'),
        ('options', {'first': 'Rome'}, 'options'),
        ('options', ['Rome'], 'options'),
        ('options', ['Rome', 2], 'options'),
        ('correct_answer', 'Milan', 'correct_answer'),
        ('difficulty', 'unknown', 'difficulty'),
        ('quiz_id', 999, 'quiz'),
        ('category_id', 999, 'category'),
    ],
)
def test_question_invalid_data(
    client: Client, question_payload: dict, field: str, value: object, error: str,
) -> None:
    """Проверяет невалидные поля и отсутствующие внешние ключи."""
    response = client.post('/api/question', {**question_payload, field: value}, content_type='application/json')
    assert response.status_code == 400
    assert error in response.json()


@pytest.mark.django_db
@pytest.mark.parametrize('field', ['options', 'difficulty', 'quiz_id', 'category_id', 'correct_answer', 'text'])
def test_question_required_fields(client: Client, question_payload: dict, field: str) -> None:
    """Проверяет обязательность полей вопроса."""
    del question_payload[field]
    response = client.post('/api/question', question_payload, content_type='application/json')
    assert response.status_code == 400
    assert field in response.json()


@pytest.mark.django_db
def test_invalid_question_update_preserves_data(client: Client, question_payload: dict) -> None:
    """Отклоняет неверный вариант ответа при обновлении без изменения записи."""
    created = client.post('/api/question', question_payload, content_type='application/json').json()
    url = f"/api/question/{created['id']}"
    response = client.put(url, {**question_payload, 'options': ['Paris', 'Berlin']}, content_type='application/json')
    assert response.status_code == 400
    assert client.get(url).json() == created


def test_swagger_includes_all_routes(client: Client) -> None:
    """Проверяет все URL и методы в сгенерированной схеме Swagger."""
    assert client.get('/swagger/').status_code == 200
    schema = client.get('/swagger.json/').json()
    assert schema['basePath'] == '/api'
    expected = {
        '/category': {'get', 'post'},
        '/category/{category_id}': {'get', 'put', 'delete'},
        '/quiz': {'get', 'post'},
        '/quiz/{id}': {'get', 'put', 'delete'},
        '/quiz/by_title/{title}': {'get'},
        '/quiz/{id}/random_question': {'get'},
        '/question': {'get', 'post'},
        '/question/{id}': {'get', 'put', 'delete'},
        '/question/by_text/{query}': {'get'},
        '/question/{id}/check': {'post'},
    }
    assert set(schema['paths']) == set(expected)
    for path, methods in expected.items():
        assert set(schema['paths'][path]) - {'parameters'} == methods
    check = schema['paths']['/question/{id}/check']
    assert check['parameters'][0]['type'] == 'integer'
    assert check['post']['responses']['200']['schema'] == {'$ref': '#/definitions/AnswerResult'}

@pytest.mark.django_db
def test_admin_lists_and_search(client: Client, question_payload: dict) -> None:
    """Проверяет страницы админки, поиск и сортировку по числу вопросов."""
    user = get_user_model().objects.create_superuser(username='admin', password=None)
    client.force_login(user)
    assert client.post('/api/question', question_payload, content_type='application/json').status_code == 201
    for model, search in (('category', 'Capitals'), ('quiz', 'Geography'), ('question', 'Italy')):
        response = client.get(f'/admin/quiz/{model}/', {'q': search})
        assert response.status_code == 200
        assert response.context['cl'].result_count == 1
    quizzes = client.get('/admin/quiz/quiz/', {'o': '-3'})
    assert quizzes.status_code == 200
    assert quizzes.context['cl'].result_list[0].question_total == 1
    detail = client.get(f"/admin/quiz/quiz/{question_payload['quiz_id']}/change/")
    assert detail.status_code == 200
    assert detail.context['inline_admin_formsets'][0].formset.initial_form_count() == 1
