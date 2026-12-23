from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from oscar.core.loading import get_model

Product = get_model("catalogue", "Product")


class KitPartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_kits", open_all=True, stdout=StringIO())
        cls.kit = Product.objects.get(upc="C172S-CLASSIC")
        cls.part = Product.objects.get(upc="PART-ALTIMETER-CLASSIC")
        cls.owner = get_user_model().objects.create_superuser("owner", password="x")

    def save(self, product=None, url=None, **changes):
        """Submit the product editor, for an existing product or a new one."""
        self.client.force_login(self.owner)
        url = url or reverse("dashboard:catalogue-product", args=[product.pk])
        page = self.client.get(url)
        data = {}
        for name in ("category", "image", "recommended", "stockrecord"):
            formset = page.context[f"{name}_formset"]
            rows = [form for form in formset.forms if form.instance.pk]
            data[f"{formset.prefix}-TOTAL_FORMS"] = len(rows)
            data[f"{formset.prefix}-INITIAL_FORMS"] = len(rows)
            for form in rows:
                data.update({field.html_name: field.value() for field in form})
        for name in ("title", "upc", "slug", "structure"):
            data[name] = page.context["form"][name].value() or ""
        data.update(changes)
        return self.client.post(
            url, {key: value for key, value in data.items() if value is not None}
        )

    def test_kit_page_lists_its_parts(self):
        page = self.client.get(self.kit.get_absolute_url())
        self.assertContains(page, "What's in this kit")
        self.assertEqual(self.kit.parts.count(), 6)
        for part in self.kit.parts.all():
            self.assertContains(page, f"<strong>{part.title}</strong>")

    def test_customers_never_see_a_part_on_its_own(self):
        page = self.client.get(self.part.get_absolute_url())
        self.assertEqual(page.status_code, 404)
        for url in ("/catalogue/", "/search/?q=Altimeter"):
            self.assertNotContains(self.client.get(url), "/altimeter_")
        url = reverse("basket:add", args=[self.part.pk])
        self.assertEqual(self.client.post(url, {"quantity": 1}).status_code, 404)

    def test_incomplete_display_counts_do_not_break_the_kit_page(self):
        one, two, three = (
            self.kit.children.get(upc=f"C172S-CLASSIC-{count}") for count in (1, 2, 3)
        )
        two.attribute_values.all().delete()
        three.stockrecords.all().delete()
        page = self.client.get(self.kit.get_absolute_url())
        self.assertEqual(
            [choice["label"] for choice in page.context["product"].display_choices],
            ["1 display", two.title],
        )

    def test_owner_chooses_what_is_in_a_kit(self):
        self.assertEqual(self.save(self.kit, parts=[self.part.pk]).status_code, 302)
        self.assertEqual(list(self.kit.parts.all()), [self.part])

    def test_editor_only_offers_parts(self):
        self.client.force_login(self.owner)
        page = self.client.get(
            reverse("dashboard:catalogue-product", args=[self.kit.pk])
        )
        offered = page.context["form"].fields["parts"].queryset
        self.assertEqual(offered.count(), 10)
        self.assertTrue(all(product.is_part for product in offered))
        self.assertContains(page, 'name="parts"', count=10)

    def test_new_part_needs_only_a_title_and_stays_hidden(self):
        url = reverse("dashboard:catalogue-product-create", args=["kit-part"])
        self.assertEqual(self.save(url=url, title="Clock").status_code, 302)
        clock = Product.objects.get(title="Clock")
        self.assertTrue(clock.is_part)
        self.assertFalse(clock.is_public)

    def test_part_in_use_cannot_be_deleted(self):
        self.client.force_login(self.owner)
        url = reverse("dashboard:catalogue-product-delete", args=[self.part.pk])
        page = self.client.post(url, follow=True)
        self.assertContains(page, "is still in these kits")
        self.assertTrue(Product.objects.filter(pk=self.part.pk).exists())
        self.part.used_in.clear()
        self.client.post(url)
        self.assertFalse(Product.objects.filter(pk=self.part.pk).exists())

    def test_deploying_keeps_the_owners_choices(self):
        self.kit.parts.set([self.part])
        Product.objects.get(upc="PART-TURN-CLASSIC").delete()
        call_command("load_kits", if_empty=True, stdout=StringIO())
        self.assertEqual(list(self.kit.parts.all()), [self.part])
        self.assertFalse(Product.objects.filter(upc="PART-TURN-CLASSIC").exists())
