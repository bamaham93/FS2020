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
        "New products stay hidden until shown. Safe to run again."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--show",
            action="append",
            default=[],
            metavar="AIRCRAFT",
            help='Make an aircraft\'s kits visible, e.g. --show "Cessna 172S".',
        )
        parser.add_argument(
            "--show-all", action="store_true", help="Make everything visible."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        unknown = set(options["show"]) - set(AIRCRAFT)
        if unknown:
            raise CommandError(
                f"Unknown aircraft: {', '.join(sorted(unknown))}. "
                f"Choose from: {', '.join(AIRCRAFT)}."
            )
        shown = set(AIRCRAFT) if options["show_all"] else set(options["show"])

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
                self.load_kit(aircraft, style, show=aircraft in shown)
        self.load_extra_display(show=bool(shown))

        visible = Product.objects.browsable().filter(is_public=True).count()
        total = Product.objects.browsable().count()
        self.stdout.write(
            self.style.SUCCESS(f"{total} products loaded; {visible} visible.")
        )

    def product_class(self, name):
        # Software: nothing to ship and nothing to run out of.
        return ProductClass.objects.get_or_create(
            name=name, defaults={"requires_shipping": False, "track_stock": False}
        )[0]

    def load_kit(self, aircraft, style, show):
        kit, created = Product.objects.get_or_create(
            upc=f"{AIRCRAFT[aircraft]}-{STYLES[style]['code']}",
            defaults={
                "structure": Product.PARENT,
                "product_class": self.software,
                "title": f"{aircraft}: {style}",
                "description": STYLES[style]["description"],
                "is_public": False,
            },
        )
        if created:
            kit.categories.add(
                create_from_breadcrumbs(f"Aircraft > {aircraft}"),
                create_from_breadcrumbs(f"Style > {style}"),
            )
        self.show(kit, show)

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

    def load_extra_display(self, show):
        extra, _ = Product.objects.get_or_create(
            upc="ADD-DISPLAY",
            defaults={
                "structure": Product.STANDALONE,
                "product_class": self.extra,
                "title": EXTRA_DISPLAY,
                "description": "Run one more display with a kit you already own.",
                "is_public": False,
            },
        )
        self.show(extra, show)
        self.price(extra, EXTRA_DISPLAY_PRICE)

    @staticmethod
    def show(product, show):
        # Only ever turns products on. Hide one from the dashboard.
        if show and not product.is_public:
            product.is_public = True
            product.save(update_fields=["is_public"])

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
