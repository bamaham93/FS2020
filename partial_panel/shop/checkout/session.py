from django.contrib import messages
from django.shortcuts import redirect
from oscar.apps.checkout.session import CheckoutSessionMixin as OscarSessionMixin


class CheckoutSessionMixin(OscarSessionMixin):
    """
    Keeps checkout closed until Stripe is connected.

    Oscar places orders without taking payment unless a project adds it, so an
    open checkout today would give kits away. Every checkout page uses this
    mixin. Remove ``dispatch`` in the change that adds Stripe, not before.
    """

    def dispatch(self, request, *args, **kwargs):
        messages.info(request, "Checkout isn't open yet. Your cart is saved.")
        return redirect("basket:summary")
