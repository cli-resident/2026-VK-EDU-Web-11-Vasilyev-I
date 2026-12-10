from .sidebar import best_members, cached_list, popular_tags


def sidebar(request) -> dict:
    return {
        'popular_tags': cached_list('popular_tags', popular_tags),
        'best_members': cached_list('best_members', best_members),
    }
