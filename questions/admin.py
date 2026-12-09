from django.contrib import admin
from django.contrib.admin.widgets import ForeignKeyRawIdWidget
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import Answer, AnswerLike, Question, QuestionLike, Tag


class AuthorIdWidget(ForeignKeyRawIdWidget):
    def label_and_url_for_value(self, value):
        return '', ''


class AnswerFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        selected = [form for form in self.forms if form.cleaned_data.get('correct') and not form.cleaned_data.get('DELETE')]
        if len(selected) > 1:
            raise ValidationError('Выберите только один правильный ответ.')

    def save(self, commit=True):
        selected = [form.instance.pk for form in self.forms if form.cleaned_data.get('correct') and not form.cleaned_data.get('DELETE')]
        if selected:
            self.instance.answers.filter(correct=True).exclude(pk=selected[0]).update(correct=False)
        return super().save(commit=commit)


class AnswerInline(admin.TabularInline):
    model = Answer
    formset = AnswerFormSet
    readonly_fields = ['author_name', 'rating']
    extra = 0
    raw_id_fields = ['author']

    @admin.display(description='Имя автора')
    def author_name(self, answer):
        return answer.author.get_full_name() or answer.author.username if answer.author_id else ''

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'author':
            kwargs['widget'] = AuthorIdWidget(db_field.remote_field, self.admin_site)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('author')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    readonly_fields = ['rating', 'answers_count']
    list_display = ['title', 'author', 'rating', 'created_at']
    search_fields = ['title', 'text', 'author__username']
    list_filter = ['created_at']
    list_select_related = ['author']
    raw_id_fields = ['author', 'tags']
    inlines = [AnswerInline]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    readonly_fields = ['rating']
    list_display = ['id', 'question', 'author', 'rating', 'correct']
    search_fields = ['text', 'author__username', 'question__title']
    list_filter = ['correct', 'created_at']
    list_select_related = ['author', 'question']
    raw_id_fields = ['author', 'question']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    readonly_fields = ['questions_count']
    list_display = ['name', 'questions_count']
    search_fields = ['name']
    list_filter = ['questions_count']


@admin.register(QuestionLike)
class QuestionLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'question', 'value']
    search_fields = ['user__username', 'question__title']
    list_filter = ['value']
    list_select_related = ['user', 'question']
    raw_id_fields = ['user', 'question']


@admin.register(AnswerLike)
class AnswerLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'answer', 'value']
    search_fields = ['user__username', 'answer__text']
    list_filter = ['value']
    list_select_related = ['user', 'answer']
    raw_id_fields = ['user', 'answer']
