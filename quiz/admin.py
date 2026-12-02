from django.contrib import admin
from django.db.models import Count, QuerySet
from django.http import HttpRequest

from .models import Category, Question, Quiz

MAX_SHORT_LENGTH = 60


def shorten(text: str, length: int = MAX_SHORT_LENGTH) -> str:
    """Обрезает длинный текст для отображения в таблице."""
    return text if len(text) <= length else f'{text[:length]}…'


class QuestionInline(admin.TabularInline):
    """Вопросы прямо на странице квиза."""

    model = Question
    extra = 0
    fields = ('category', 'text', 'difficulty', 'options', 'correct_answer', 'description', 'explanation')
    autocomplete_fields = ('category',)
    show_change_link = True


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title')
    search_fields = ('title',)
    ordering = ('title',)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'short_description', 'questions_count')
    search_fields = ('title', 'description')
    ordering = ('title',)
    inlines = (QuestionInline,)

    def get_queryset(self, request: HttpRequest) -> QuerySet[Quiz]:
        """Добавляет число вопросов одним запросом для всего списка."""
        return super().get_queryset(request).annotate(question_total=Count('questions'))

    @admin.display(description='Описание')
    def short_description(self, obj: Quiz) -> str:
        """Показывает начало описания квиза."""
        return shorten(obj.description)

    @admin.display(description='Вопросов', ordering='question_total')
    def questions_count(self, obj: Quiz) -> int:
        """Показывает число вопросов из аннотации запроса."""
        return obj.question_total


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'short_text', 'quiz', 'category', 'difficulty', 'options_count',
    )
    list_filter = ('quiz', 'category', 'difficulty')
    search_fields = ('text', 'description', 'correct_answer')
    list_select_related = ('quiz', 'category')
    ordering = ('quiz', 'category', 'id')
    list_per_page = 25
    autocomplete_fields = ('quiz', 'category')

    fieldsets = (
        (None, {
            'fields': ('quiz', 'category', 'difficulty', 'text', 'description'),
        }),
        ('Ответы', {
            'fields': ('options', 'correct_answer', 'explanation'),
        }),
    )

    @admin.display(description='Вопрос')
    def short_text(self, obj: Question) -> str:
        """Показывает начало текста вопроса."""
        return shorten(obj.text)

    @admin.display(description='Вариантов')
    def options_count(self, obj: Question) -> int:
        """Показывает число вариантов ответа."""
        return len(obj.options) if isinstance(obj.options, list) else 0
