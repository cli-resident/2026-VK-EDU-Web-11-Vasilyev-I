from ipaddress import ip_address
from django.conf import settings


def show_toolbar(request) -> bool:
    if not settings.DEBUG:
        return False
    try:
        address = ip_address(request.META.get('REMOTE_ADDR', ''))
    except ValueError:
        return False
    return address.is_loopback or (address.is_private and request.user.is_staff)
