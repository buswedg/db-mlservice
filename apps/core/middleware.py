from collections.abc import Callable

from django.conf import settings
from django.core.exceptions import MiddlewareNotUsed
from django.http import HttpRequest, HttpResponse

try:
    import sentry_sdk
except ImportError:
    sentry_sdk = None


class SentryUserMiddleware:
    """Attach authenticated user IDs to the active Sentry scope."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

        if not getattr(settings, "SENTRY_ENABLED", False) or sentry_sdk is None:
            raise MiddlewareNotUsed

    def __call__(self, request: HttpRequest) -> HttpResponse:
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False) and sentry_sdk is not None:
            sentry_sdk.set_user({"id": user.id})
        return self.get_response(request)
