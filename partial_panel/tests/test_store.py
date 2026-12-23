from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse
from oscar.core.loading import get_model

Category = get_model("catalogue", "Category")
Order = get_model("order", "Order")
Product = get_model("catalogue", "Product")


def load_kits(**options):
    call_command("load_kits", stdout=StringIO(), **options)


class LoadKitsTests(TestCase):
    def test_new_kits_are_hidden(self):
        load_kits()
        self.assertEqual(Product.objects.filter(structure="parent").count(), 8)
        self.assertEqual(Product.objects.filter(structure="child").count(), 24)
        self.assertFalse(Product.objects.browsable().filter(is_public=True).exists())
        self.assertContains(self.client.get("/", follow=True), "Nothing here yet")

    def test_one_aircraft_can_open_alone(self):
        load_kits(show=["Cessna 172S"])
        page = self.client.get(reverse("catalogue:index"))
        self.assertContains(page, "Cessna 172S: Classic")
        self.assertNotContains(page, "Piper PA-28: Classic")

    def test_running_again_changes_nothing_but_prices(self):
        load_kits(show_all=True)
        before = Product.objects.count()
        kit = Product.objects.get(upc="C172S-CLASSIC")
        kit.title = "Edited in the dashboard"
        kit.save()
        load_kits()
        kit.refresh_from_db()
        self.assertEqual(Product.objects.count(), before)
        self.assertEqual(kit.title, "Edited in the dashboard")
        self.assertTrue(kit.is_public)

    def test_unknown_aircraft_is_refused(self):
        with self.assertRaises(CommandError):
            load_kits(show=["Boeing 747"])


class StorePagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_kits(show_all=True)
        cls.kit = Product.objects.get(upc="C172S-MIXED")

    def test_every_category_lists_its_kits(self):
        expected = {"Aircraft": 8, "Style": 8, "Cessna 172S": 4, "Piper PA-28": 4}
        for category in Category.objects.all():
            with self.subTest(category=category.name):
                page = self.client.get(category.get_absolute_url())
                self.assertEqual(
                    len(page.context["products"]), expected.get(category.name, 2)
                )

    def test_kit_page_offers_each_display_count(self):
        page = self.client.get(self.kit.get_absolute_url())
        self.assertEqual(
            [
                (c["displays"], c["price"])
                for c in page.context["product"].display_choices
            ],
            [(1, Decimal("39.00")), (2, Decimal("58.00")), (3, Decimal("77.00"))],
        )
        self.assertContains(page, 'name="child_id"', count=3)

    def test_listing_shows_lowest_price(self):
        self.assertContains(self.client.get(reverse("catalogue:index")), "From $39.00")

    def test_menu_separates_group_names_from_links(self):
        page = self.client.get(reverse("catalogue:index"))
        self.assertContains(page, '<span class="store-nav__group">Aircraft</span>')
        self.assertContains(page, ">Cessna 172S</a>")

    def test_display_count_page_goes_to_its_kit(self):
        page = self.client.get(self.kit.children.first().get_absolute_url())
        self.assertRedirects(page, self.kit.get_absolute_url(), status_code=301)

    def test_store_has_no_link_to_the_personal_site(self):
        for url in ("/", self.kit.get_absolute_url(), reverse("basket:summary")):
            with self.subTest(url=url):
                self.assertNotContains(
                    self.client.get(url, follow=True), "jacob-mcgowin", msg_prefix=url
                )


class BasketAndCheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_kits(show_all=True)
        cls.kit = Product.objects.get(upc="C172S-MIXED")

    def add_three_displays(self):
        choice = self.kit.children.get(upc="C172S-MIXED-3")
        return self.client.post(
            reverse("basket:add", kwargs={"pk": self.kit.pk}),
            {"child_id": choice.pk, "quantity": 1},
            follow=True,
        )

    def test_kit_goes_in_the_basket_at_the_right_price(self):
        self.add_three_displays()
        page = self.client.get(reverse("basket:summary"))
        self.assertEqual(page.context["basket"].total_excl_tax, Decimal("77.00"))
        self.assertContains(page, "Checkout isn't open yet", html=False)
        self.assertNotContains(page, reverse("checkout:index"))

    def test_hidden_product_cannot_be_added(self):
        Product.objects.filter(pk=self.kit.pk).update(is_public=False)
        self.assertEqual(self.add_three_displays().status_code, 404)

    def test_no_checkout_page_can_place_an_unpaid_order(self):
        self.add_three_displays()
        for name in (
            "index",
            "shipping-address",
            "shipping-method",
            "payment-method",
            "payment-details",
            "preview",
        ):
            for method in (self.client.get, self.client.post):
                with self.subTest(page=name, method=method.__name__):
                    page = method(
                        reverse(f"checkout:{name}"),
                        {
                            "action": "place_order",
                            "username": "buyer@example.com",
                            "options": "anonymous",
                        },
                    )
                    self.assertRedirects(page, reverse("basket:summary"))
        self.assertFalse(Order.objects.exists())


class AccountTests(TestCase):
    def test_customer_can_register_and_reach_their_account(self):
        self.client.post(
            reverse("customer:register"),
            {
                "email": "buyer@example.com",
                "password1": "a-long-test-phrase-9",
                "password2": "a-long-test-phrase-9",
            },
        )
        self.assertTrue(
            get_user_model().objects.filter(email="buyer@example.com").exists()
        )
        self.assertEqual(
            self.client.get(reverse("customer:profile-view")).status_code, 200
        )
