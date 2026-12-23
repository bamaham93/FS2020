from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse


class StoreAccessMiddleware:
    """
    Fits Oscar's access rules to this site while the two share logins.

    - The dashboard is for superusers. Oscar would let in any staff member, and
      the dashboard lists every user of this site.
    - Oscar's own customer accounts, sign-up and password pages are closed.
    """

    PASSWORD_PAGES = {
        "password-reset",
        "password-reset-done",
        "password-reset-confirm",
        "password-reset-complete",
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        match = request.resolver_match
        if "dashboard" in match.namespaces:
            if not request.user.is_authenticated:
                target = request.get_full_path()
                if match.url_name in {"login", "logout"}:
                    target = reverse("dashboard:index")
                return redirect_to_login(target, reverse("admin:login"))
            if not request.user.is_superuser:
                raise PermissionDenied
        elif "customer" in match.namespaces or match.url_name in self.PASSWORD_PAGES:
            return redirect("catalogue:index")
        return None
