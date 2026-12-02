"""Маршруты REST API."""

from django.urls import path

from quiz.views.category import CategoryDetailView, CategoryListView
from quiz.views.question import QuestionByTextView, QuestionCheckView, QuestionDetailView, QuestionListView
from quiz.views.quiz import QuizByTitleView, QuizDetailView, QuizListView, QuizRandomQuestionView


urlpatterns = [
    path('category', CategoryListView.as_view(), name='category-list'),
    path('category/<int:category_id>', CategoryDetailView.as_view(), name='category-get-by-id'),
    path('quiz', QuizListView.as_view(), name='quiz-list'),
    path('quiz/<int:id>', QuizDetailView.as_view(), name='quiz-detail'),
    path('quiz/by_title/<str:title>', QuizByTitleView.as_view(), name='quiz-by-title'),
    path('quiz/<int:id>/random_question', QuizRandomQuestionView.as_view(), name='quiz-random-question'),
    path('question', QuestionListView.as_view(), name='question-list'),
    path('question/<int:id>', QuestionDetailView.as_view(), name='question-detail'),
    path('question/by_text/<str:query>', QuestionByTextView.as_view(), name='question-by-text'),
    path('question/<int:id>/check', QuestionCheckView.as_view(), name='question-check'),
]
