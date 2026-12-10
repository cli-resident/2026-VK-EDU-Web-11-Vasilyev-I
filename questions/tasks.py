import requests
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from .models import Answer


@shared_task(autoretry_for=(requests.RequestException,), retry_backoff=True, max_retries=3)
def publish_answer(answer_id):
    answer = Answer.objects.select_related('author__profile', 'question').get(pk=answer_id)
    data = {
        'id': answer.pk, 'text': answer.text, 'author': str(answer.author.profile),
        'avatar': answer.author.profile.avatar_url, 'created_at': answer.created_at.isoformat(),
        'rating': answer.rating, 'count': answer.question.answers_count,
    }
    response = requests.post(settings.CENTRIFUGO_API_URL + '/publish',
        headers={'X-API-Key': settings.CENTRIFUGO_API_KEY},
        json={'channel': f'questions:{answer.question_id}', 'data': data}, timeout=5)
    response.raise_for_status()
    if response.json().get('error'):
        raise requests.RequestException('Centrifugo rejected publication')


@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=3)
def email_answer(answer_id):
    answer = Answer.objects.select_related('question__author').get(pk=answer_id)
    question = answer.question
    if question.author.email:
        send_mail('Новый ответ на ваш вопрос',
            f'На вопрос «{question.title}» появился ответ.\n{settings.SITE_URL}{answer.get_absolute_url()}',
            settings.DEFAULT_FROM_EMAIL, [question.author.email])
