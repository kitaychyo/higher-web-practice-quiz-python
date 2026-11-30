from django.contrib import admin

from .models import Category, Question, Quiz

MAX_SHORT_LENGTH = 60


def shorten(text, length=MAX_SHORT_LENGTH):
    """Обрезает длинный текст для отображения в таблице."""
    return text if len(text) <= length else f'{text[:length]}…'


class QuestionInline(admin.TabularInline):
    """Вопросы прямо на странице квиза."""

    model = Question
    extra = 0
    fields = ('category', 'text', 'difficulty')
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

    @admin.display(description='Описание')
    def short_description(self, obj):
        return shorten(obj.description)

    @admin.display(description='Вопросов')
    def questions_count(self, obj):
        return obj.questions.count()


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

    fieldsets = (
        (None, {
            'fields': ('quiz', 'category', 'difficulty', 'text', 'description'),
        }),
        ('Ответы', {
            'fields': ('options', 'correct_answer', 'explanation'),
        }),
    )

    @admin.display(description='Вопрос')
    def short_text(self, obj):
        return shorten(obj.text)

    @admin.display(description='Вариантов')
    def options_count(self, obj):
        return len(obj.options) if isinstance(obj.options, list) else 0