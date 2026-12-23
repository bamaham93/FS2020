from django.contrib import messages
from django.shortcuts import redirect
from oscar.apps.dashboard.catalogue import views as oscar_views


class ProductDeleteView(oscar_views.ProductDeleteView):
    def dispatch(self, request, *args, **kwargs):
        product = self.get_object()
        kits = list(product.used_in.order_by("title"))
        if kits:
            names = ", ".join(kit.get_title() for kit in kits)
            messages.error(
                request,
                f"{product.get_title()} is still in these kits: {names}. "
                "Take it out of them first.",
            )
            return redirect("dashboard:catalogue-product", pk=product.pk)
        return super().dispatch(request, *args, **kwargs)
