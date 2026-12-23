from django.http import Http404
from django.shortcuts import get_object_or_404
from oscar.apps.basket.views import *  # noqa: F401,F403
from oscar.apps.basket.views import BasketAddView as OscarBasketAddView


class BasketAddView(OscarBasketAddView):
    def post(self, request, *args, **kwargs):
        # Oscar lets a hidden product be added by anyone who guesses its number.
        product = get_object_or_404(self.product_model, pk=kwargs["pk"])
        if product.is_child:
            product = product.parent
        if product.coming_soon or product.is_part:
            raise Http404
        if not product.is_public and not request.user.is_staff:
            raise Http404
        return super().post(request, *args, **kwargs)
