from django.db import models
from oscar.apps.catalogue.abstract_models import AbstractProduct


class Product(AbstractProduct):
    coming_soon = models.BooleanField(
        default=True,
        help_text="List it without a price or an add-to-cart button.",
    )

    @property
    def starting_price(self):
        """
        Lowest price a customer can pay for this product, or None.

        Oscar shows the price of whichever child comes first, which for a kit
        is the largest one, so pages use this for "from $39" instead.
        """
        sellable = self.get_public_children() if self.is_parent else [self]
        prices = [
            record.price
            for item in sellable
            for record in item.stockrecords.all()
            if record.price is not None
        ]
        return min(prices, default=None)

    @property
    def is_on_sale(self):
        """False while it is coming soon or still has no price."""
        return not self.coming_soon and self.starting_price is not None

    @property
    def display_choices(self):
        """The kit's display counts, smallest first, for the picker."""
        children = self.get_public_children().prefetch_related("stockrecords")
        choices = [
            {
                "product": child,
                "displays": child.attr.displays,
                "price": child.starting_price,
            }
            for child in children
        ]
        return sorted(choices, key=lambda choice: choice["displays"])


from oscar.apps.catalogue.models import *  # noqa: E402,F401,F403
