from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('questions', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='answer',
            name='rating',
            field=models.IntegerField(default=0, editable=False, verbose_name='Рейтинг'),
        ),
        migrations.AlterField(
            model_name='question',
            name='answers_count',
            field=models.PositiveIntegerField(default=0, editable=False, verbose_name='Количество ответов'),
        ),
        migrations.AlterField(
            model_name='question',
            name='rating',
            field=models.IntegerField(default=0, editable=False, verbose_name='Рейтинг'),
        ),
        migrations.AlterField(
            model_name='tag',
            name='name',
            field=models.SlugField(allow_unicode=True, unique=True, verbose_name='Название'),
        ),
        migrations.AlterField(
            model_name='tag',
            name='questions_count',
            field=models.PositiveIntegerField(db_index=True, default=0, editable=False, verbose_name='Количество вопросов'),
        ),
    ]
