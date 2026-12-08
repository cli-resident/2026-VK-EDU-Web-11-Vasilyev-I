from django.db import migrations, models
from django.db.models import OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce


def create_profiles(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Profile = apps.get_model('core', 'Profile')
    users = User.objects.filter(profile__isnull=True).values_list('pk', flat=True).iterator(chunk_size=1000)
    batch = []
    for user_id in users:
        batch.append(Profile(user_id=user_id))
        if len(batch) == 1000:
            Profile.objects.bulk_create(batch, ignore_conflicts=True)
            batch = []
    Profile.objects.bulk_create(batch, ignore_conflicts=True)
    Question = apps.get_model('questions', 'Question')
    Answer = apps.get_model('questions', 'Answer')
    def total(model):
        rows = model.objects.filter(author_id=OuterRef('user_id')).values('author_id').annotate(total=Sum('rating')).values('total')
        return Coalesce(Subquery(rows, output_field=models.IntegerField()), Value(0))
    Profile.objects.update(rating=total(Question) + total(Answer))


class Migration(migrations.Migration):
    dependencies = [('core', '0002_alter_profile_rating'), ('questions', '0003_repair_tags_and_counts')]
    operations = [migrations.RunPython(create_profiles, migrations.RunPython.noop)]
