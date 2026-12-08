from django.db import migrations, models
from django.db.models import Count, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils.text import slugify


def repair_data(apps, schema_editor):
    Tag = apps.get_model('questions', 'Tag')
    Question = apps.get_model('questions', 'Question')
    Answer = apps.get_model('questions', 'Answer')
    QuestionLike = apps.get_model('questions', 'QuestionLike')
    AnswerLike = apps.get_model('questions', 'AnswerLike')
    Profile = apps.get_model('core', 'Profile')
    names = set(Tag.objects.values_list('name', flat=True))
    changed = []
    for tag in Tag.objects.all().iterator(chunk_size=1000):
        name = slugify(tag.name, allow_unicode=True)[:50] or f'tag-{tag.pk}'
        if name != tag.name:
            if name in names:
                name = f'{name[:35]}-{tag.pk}'
            base = name[:30]
            number = 1
            while name in names:
                name = f'{base}-{tag.pk}-{number}'
                number += 1
            names.add(name)
            tag.name = name
            changed.append(tag)
    Tag.objects.bulk_update(changed, ['name'], batch_size=1000)

    def total(query, group, field):
        rows = query.values(group).annotate(total=Sum(field)).values('total')
        return Coalesce(Subquery(rows, output_field=models.IntegerField()), Value(0))

    Question.objects.update(rating=total(QuestionLike.objects.filter(question_id=OuterRef('pk')), 'question_id', 'value'))
    Answer.objects.update(rating=total(AnswerLike.objects.filter(answer_id=OuterRef('pk')), 'answer_id', 'value'))
    answers = Answer.objects.filter(question_id=OuterRef('pk')).values('question_id').annotate(total=Count('pk')).values('total')
    Question.objects.update(answers_count=Coalesce(Subquery(answers), Value(0)))
    through = Question.tags.through
    tags = through.objects.filter(tag_id=OuterRef('pk')).values('tag_id').annotate(total=Count('pk')).values('total')
    Tag.objects.update(questions_count=Coalesce(Subquery(tags), Value(0)))
    Profile.objects.update(rating=total(Question.objects.filter(author_id=OuterRef('user_id')), 'author_id', 'rating') + total(Answer.objects.filter(author_id=OuterRef('user_id')), 'author_id', 'rating'))


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0002_alter_profile_rating'),
        ('questions', '0002_alter_answer_rating_alter_question_answers_count_and_more'),
    ]
    operations = [migrations.RunPython(repair_data, migrations.RunPython.noop)]
