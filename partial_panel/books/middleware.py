from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse


class OwnerOnlyBooksMiddleware:
    """
    Limits the bookkeeping pages to superusers.

    Django-Ledger only checks that someone is signed in, and store customers
    are signed-in users too.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if "django_ledger" not in request.resolver_match.namespaces:
            return None
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("admin:login"))
        if not (request.user.is_active and request.user.is_superuser):
            raise PermissionDenied
        return None
