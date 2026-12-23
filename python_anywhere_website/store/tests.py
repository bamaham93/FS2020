import os
import tempfile
from io import StringIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core import mail
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from oscar.core.loading import get_model

from main_app.secret_key import load_or_create_secret_key

Product = get_model("catalogue", "Product")


class StoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_kits", stdout=StringIO())
        cls.kit = Product.objects.get(upc="C172S-CLASSIC")

    def test_menu_tab_opens_the_oscar_store(self):
        page = self.client.get(reverse("start_here"))
        self.assertContains(
            page, '<a class="nav-link" href="/store/">Store</a>', html=True
        )
        page = self.client.get("/store/", follow=True)
        self.assertContains(page, "Coming soon", count=9)
        self.assertNotContains(page, "$39")

    def test_store_pages_do_not_link_back_to_the_site(self):
        for url in ("/store/", self.kit.get_absolute_url(), reverse("basket:summary")):
            with self.subTest(url=url):
                page = self.client.get(url, follow=True)
                self.assertNotContains(page, "McGowin")
                self.assertNotContains(page, 'href="/"')

    def test_checkout_is_closed(self):
        page = self.client.post(reverse("checkout:preview"), {"action": "place_order"})
        self.assertRedirects(page, reverse("basket:summary"))

    def test_customer_accounts_are_closed(self):
        users = get_user_model().objects.count()
        for name in ("customer:register", "customer:login", "password-reset"):
            for method in (self.client.get, self.client.post):
                with self.subTest(page=name, method=method.__name__):
                    self.assertRedirects(
                        method(
                            reverse(name),
                            {
                                "email": "a@example.com",
                                "password1": "long-phrase-91",
                                "password2": "long-phrase-91",
                            },
                        ),
                        reverse("catalogue:index"),
                    )
        self.assertEqual(get_user_model().objects.count(), users)


class ManagingProductsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_kits", stdout=StringIO())

    def sign_in(self, **flags):
        self.client.force_login(
            get_user_model().objects.create_user("someone", password="x", **flags)
        )

    def test_dashboard_asks_for_the_usual_admin_login(self):
        page = self.client.get(reverse("dashboard:catalogue-product-list"))
        self.assertRedirects(page, "/admin/login/?next=/store/dashboard/catalogue/")

    def test_dashboard_refuses_everyone_but_superusers(self):
        for flags in ({}, {"is_staff": True}):
            with self.subTest(flags=flags):
                get_user_model().objects.filter(username="someone").delete()
                self.sign_in(**flags)
                for name in ("dashboard:index", "dashboard:users-index"):
                    self.assertEqual(self.client.get(reverse(name)).status_code, 403)

    def test_short_dashboard_address_works(self):
        self.sign_in(is_staff=True, is_superuser=True)
        self.assertRedirects(self.client.get("/dashboard/"), "/store/dashboard/")
        page = self.client.get(reverse("start_here"))
        self.assertContains(page, "Store Dashboard")

    def test_owner_can_use_the_dashboard_and_the_admin(self):
        self.sign_in(is_staff=True, is_superuser=True)
        kit = Product.objects.get(upc="C172S-CLASSIC")
        for url in (
            reverse("dashboard:index"),
            reverse("dashboard:catalogue-product-list"),
            reverse("dashboard:catalogue-product", kwargs={"pk": kit.pk}),
            reverse("admin:catalogue_product_changelist"),
            reverse("admin:catalogue_product_change", args=[kit.pk]),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)


class SiteTests(TestCase):
    def test_password_reset_email_uses_the_real_address(self):
        self.assertEqual(Site.objects.get_current().domain, "www.jacob-mcgowin.us")
        get_user_model().objects.create_user("a", "a@example.com", "x")
        self.client.post(reverse("password_reset"), {"email": "a@example.com"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertNotIn("example.com/", mail.outbox[0].body)

    def test_uploads_are_served_with_debug_off(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "photo.txt").write_text("a photo")
            with override_settings(MEDIA_ROOT=folder, DEBUG=False):
                page = self.client.get("/media/photo.txt")
                self.assertEqual(b"".join(page.streaming_content), b"a photo")
                self.assertEqual(self.client.get("/media/none.txt").status_code, 404)


class SecretKeyTests(SimpleTestCase):
    def test_key_is_created_once_and_kept(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "key")
            key = load_or_create_secret_key(path)
            self.assertGreaterEqual(len(key), 50)
            self.assertEqual(load_or_create_secret_key(path), key)
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
