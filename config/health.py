from collections.abc import Callable

from django.http import HttpRequest, HttpResponse


class HealthCheckMiddleware:
    """Short-circuit /healthz/ before ALLOWED_HOSTS, SSL redirect, and session middleware."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path in ("/healthz", "/healthz/"):
            return HttpResponse("ok", content_type="text/plain", status=200)
        return self.get_response(request)
