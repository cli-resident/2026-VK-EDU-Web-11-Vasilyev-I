from celery import shared_task
from django.core.cache import cache
from .sidebar import best_members, popular_tags


@shared_task
def refresh_tags():
    cache.set('popular_tags', popular_tags())


@shared_task
def refresh_members():
    cache.set('best_members', best_members())
