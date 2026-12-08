from django.http import JsonResponse
from django.views.csrf import csrf_failure as html_csrf_failure


def csrf_failure(request, reason=''):
    route = request.resolver_match
    if route and route.app_name == 'questions' and route.url_name in ['question_vote', 'answer_vote', 'correct_answer']:
        return JsonResponse({'error': 'Не удалось проверить CSRF-токен. Обновите страницу и попробуйте снова.'}, status=403)
    return html_csrf_failure(request, reason=reason)
