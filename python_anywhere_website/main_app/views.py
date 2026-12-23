from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import redirect, render

from .store_listings import AIRCRAFT, STYLES


# Create your views here.
def redirect_home(request):
    """
    Redirects to the FS2020 app home page.
    """
    response = redirect("core_app:index")
    return response


def robots_txt(request):
    """
    Serve robots.txt for crawlers.
    """
    return HttpResponse(
        "User-agent: *\nDisallow: /prayer/\n",
        content_type="text/plain",
    )


def store(request):
    """
    Send visitors to the Partial Panel store, or show what is coming until it is hosted.

    The store is a separate Django project in ``partial_panel``.
    """
    if settings.PARTIAL_PANEL_STORE_URL:
        return redirect(settings.PARTIAL_PANEL_STORE_URL)
    return render(
        request, "store/coming_soon.html", {"aircraft": AIRCRAFT, "styles": STYLES}
    )
