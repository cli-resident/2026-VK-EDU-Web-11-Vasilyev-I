import calendar
from datetime import timedelta
from django.contrib.auth.models import User
from django.core.cache import cache
from django.db.models import Count, Q, Sum
from django.utils import timezone
from questions.models import Tag


def popular_tags() -> list:
    today = timezone.localdate()
    month = (today.month - 4) % 12 + 1
    year = today.year - (today.month <= 3)
    start = today.replace(year=year, month=month, day=min(today.day, calendar.monthrange(year, month)[1]))
    return list(Tag.objects.annotate(total=Count('questions', filter=Q(questions__created_at__date__gte=start))).filter(total__gt=0).order_by('-total', 'name').values_list('name', flat=True)[:10])


def best_members() -> list:
    start = timezone.now() - timedelta(days=7)
    from questions.models import Question, Answer
    scores = {}
    for model in [Question, Answer]:
        rows = model.objects.filter(created_at__gte=start).values('author_id').annotate(total=Sum('rating'))
        for row in rows:
            scores[row['author_id']] = scores.get(row['author_id'], 0) + row['total']
    ids = sorted(scores, key=lambda user_id: (-scores[user_id], user_id))[:10]
    users = User.objects.in_bulk(ids)
    return [users[user_id].get_full_name() or users[user_id].username for user_id in ids]


def cached_list(key, loader) -> list:
    result = cache.get(key)
    if result is None:
        result = loader()
        cache.set(key, result)
    return result
