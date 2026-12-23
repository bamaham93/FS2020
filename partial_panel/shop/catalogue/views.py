from django.http import Http404, HttpResponsePermanentRedirect
from django.shortcuts import get_object_or_404
from django.views.generic import ListView
from oscar.apps.catalogue.views import ProductDetailView as OscarProductDetailView
from oscar.core.loading import get_model

from .models import KIT_PART

Category = get_model("catalogue", "Category")
Product = get_model("catalogue", "Product")


class ProductDetailView(OscarProductDetailView):
    # "3 displays" is a choice on the kit page, not a page of its own.
    enforce_parent = True


class CatalogueView(ListView):
    """
    Everything on sale.

    Reads the database directly. Oscar's own browse pages need a search server
    such as Solr; without one its category pages come up empty.
    """

    context_object_name = "products"
    template_name = "oscar/catalogue/browse.html"
    paginate_by = 24

    def get_queryset(self):
        return (
            Product.objects.browsable()
            .filter(is_public=True)
            .exclude(product_class__slug=KIT_PART)
            .prefetch_related("children__stockrecords", "stockrecords")
            .order_by("title")
        )


class ProductCategoryView(CatalogueView):
    """Kits for one aircraft or one style."""

    template_name = "oscar/catalogue/category.html"

    def get(self, request, *args, **kwargs):
        self.category = get_object_or_404(Category, pk=kwargs["pk"])
        if not (self.category.is_public or request.user.is_staff):
            raise Http404
        expected = self.category.get_absolute_url()
        if request.path != expected:
            return HttpResponsePermanentRedirect(expected)
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        categories = self.category.get_descendants_and_self()
        return super().get_queryset().filter(categories__in=categories).distinct()

    def get_context_data(self, **kwargs):
        return super().get_context_data(category=self.category, **kwargs)
