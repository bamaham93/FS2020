from django.db import models
from oscar.apps.catalogue.abstract_models import AbstractProduct

# Slug of the product type for items that only exist inside kits.
KIT_PART = "kit-part"


class Product(AbstractProduct):
    coming_soon = models.BooleanField(
        default=True,
        help_text="List it without a price or an add-to-cart button.",
    )

    parts = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="used_in",
        limit_choices_to={"product_class__slug": KIT_PART},
        verbose_name="What's in this kit",
        help_text="Customers see these listed on the kit's page.",
    )

    @property
    def is_part(self):
        """True for an item customers only ever see inside a kit."""
        return bool(self.product_class) and self.product_class.slug == KIT_PART

    @property
    def kit_parts(self):
        """What the customer gets, in the order the parts were created."""
        return self.parts.order_by("pk")

    def save(self, *args, **kwargs):
        if self.is_part:
            self.is_public = False
        super().save(*args, **kwargs)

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
        """
        The kit's display counts, smallest first, for the picker.

        A choice without its Displays number is still offered, by its title.
        One without a price can't be bought, so it is left out.
        """
        children = self.get_public_children().prefetch_related("stockrecords")
        choices = []
        for child in children:
            if child.starting_price is None:
                continue
            displays = getattr(child.attr, "displays", None)
            label = child.get_title()
            if displays:
                label = f"{displays} display{'s' if displays > 1 else ''}"
            choices.append(
                {
                    "product": child,
                    "displays": displays,
                    "label": label,
                    "price": child.starting_price,
                }
            )
        return sorted(choices, key=lambda choice: choice["displays"] or float("inf"))


from oscar.apps.catalogue.models import *  # noqa: E402,F401,F403
