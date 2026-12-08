from django.conf import settings


def show_toolbar(request) -> bool:
    if not settings.DEBUG:
        return False
    from debug_toolbar.middleware import show_toolbar_with_docker
    return show_toolbar_with_docker(request)
