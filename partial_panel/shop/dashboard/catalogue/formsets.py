from oscar.apps.dashboard.catalogue import formsets as oscar_formsets

from shop.catalogue.models import KIT_PART


class ProductCategoryFormSet(oscar_formsets.ProductCategoryFormSet):
    def __init__(self, product_class, user, *args, **kwargs):
        self.for_part = product_class.slug == KIT_PART
        super().__init__(product_class, user, *args, **kwargs)

    def clean(self):
        # Categories are how customers browse, and they never browse to a part.
        if not self.for_part:
            super().clean()
