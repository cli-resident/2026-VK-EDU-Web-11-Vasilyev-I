from debug_toolbar.middleware import show_toolbar_with_docker


def show_toolbar(request) -> bool:
    return show_toolbar_with_docker(request)
