from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from oscar.apps.catalogue.categories import create_from_breadcrumbs
from oscar.core.loading import get_model

from shop.catalogue.kits import AIRCRAFT, EXTRA_DISPLAY_PRICE, KIT_PRICES, STYLES

Partner = get_model("partner", "Partner")
Product = get_model("catalogue", "Product")
ProductAttribute = get_model("catalogue", "ProductAttribute")
ProductClass = get_model("catalogue", "ProductClass")
StockRecord = get_model("partner", "StockRecord")

EXTRA_DISPLAY = "Add a display"


class Command(BaseCommand):
    help = (
        "Create the aircraft kits and set their prices from shop/catalogue/kits.py. "
        "New products are listed as coming soon until opened. Safe to run again."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--open",
            action="append",
            default=[],
            metavar="AIRCRAFT",
            help='Put an aircraft\'s kits on sale, e.g. --open "Cessna 172S".',
        )
        parser.add_argument(
            "--open-all", action="store_true", help="Put everything on sale."
        )

        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Do nothing if any product exists. Used when deploying.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["if_empty"] and Product.objects.exists():
            self.stdout.write("Products already exist; nothing loaded.")
            return

        unknown = set(options["open"]) - set(AIRCRAFT)
        if unknown:
            raise CommandError(
                f"Unknown aircraft: {', '.join(sorted(unknown))}. "
                f"Choose from: {', '.join(AIRCRAFT)}."
            )
        opened = set(AIRCRAFT) if options["open_all"] else set(options["open"])

        self.partner, _ = Partner.objects.get_or_create(
            code="partial-panel", defaults={"name": "Partial Panel"}
        )
        self.software = self.product_class("Software kit")
        self.extra = self.product_class("Display add-on")
        ProductAttribute.objects.get_or_create(
            product_class=self.software,
            code="displays",
            defaults={"name": "Displays", "type": ProductAttribute.INTEGER},
        )

        for aircraft in AIRCRAFT:
            for style in STYLES:
                self.load_kit(aircraft, style, on_sale=aircraft in opened)
        self.load_extra_display(on_sale=bool(opened))

        listed = Product.objects.browsable()
        on_sale = listed.filter(coming_soon=False).count()
        self.stdout.write(
            self.style.SUCCESS(f"{listed.count()} products listed; {on_sale} on sale.")
        )

    def product_class(self, name):
        # Software: nothing to ship and nothing to run out of.
        return ProductClass.objects.get_or_create(
            name=name, defaults={"requires_shipping": False, "track_stock": False}
        )[0]

    def load_kit(self, aircraft, style, on_sale):
        kit, created = Product.objects.get_or_create(
            upc=f"{AIRCRAFT[aircraft]}-{STYLES[style]['code']}",
            defaults={
                "structure": Product.PARENT,
                "product_class": self.software,
                "title": f"{aircraft}: {style}",
                "description": STYLES[style]["description"],
                "is_public": True,
            },
        )
        if created:
            kit.categories.add(
                create_from_breadcrumbs(f"Aircraft > {aircraft}"),
                create_from_breadcrumbs(f"Style > {style}"),
            )
        self.put_on_sale(kit, on_sale)

        for count, price in KIT_PRICES.items():
            choice, _ = Product.objects.get_or_create(
                upc=f"{kit.upc}-{count}",
                defaults={
                    "structure": Product.CHILD,
                    "parent": kit,
                    "title": f"{kit.title}, {count} display{'s' if count > 1 else ''}",
                    "is_public": True,
                },
            )
            choice.attr.displays = count
            choice.attr.save()
            self.price(choice, price)

    def load_extra_display(self, on_sale):
        extra, _ = Product.objects.get_or_create(
            upc="ADD-DISPLAY",
            defaults={
                "structure": Product.STANDALONE,
                "product_class": self.extra,
                "title": EXTRA_DISPLAY,
                "description": "Run one more display with a kit you already own.",
                "is_public": True,
            },
        )
        self.put_on_sale(extra, on_sale)
        self.price(extra, EXTRA_DISPLAY_PRICE)

    @staticmethod
    def put_on_sale(product, on_sale):
        # Only ever opens a product. Close or hide one from the admin.
        if on_sale and product.coming_soon:
            product.coming_soon = False
            product.save(update_fields=["coming_soon"])

    def price(self, product, price):
        StockRecord.objects.update_or_create(
            product=product,
            partner=self.partner,
            defaults={
                "partner_sku": product.upc,
                "price": price,
                "price_currency": "USD",
            },
        )
