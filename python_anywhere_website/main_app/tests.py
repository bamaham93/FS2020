from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(PARTIAL_PANEL_STORE_URL="")
class StoreTabTests(TestCase):
    def test_menu_has_a_store_tab(self):
        page = self.client.get(reverse("start_here"))
        self.assertContains(
            page, '<a class="nav-link" href="/store/">Store</a>', html=True
        )

    def test_holding_page_has_no_links_back_to_the_site(self):
        page = self.client.get(reverse("store"))
        self.assertContains(page, "Partial Panel")
        self.assertNotContains(page, "<a ")
        self.assertNotContains(page, "McGowin")

    def test_every_kit_is_listed_as_coming_soon_without_a_price(self):
        page = self.client.get(reverse("store"))
        self.assertContains(page, 'class="kit"', count=8)
        self.assertContains(page, '<p class="status">Coming soon</p>', count=8)
        self.assertContains(page, "Cessna 172S")
        self.assertContains(page, "Piper PA-28")
        self.assertNotContains(page, "$")

    @override_settings(PARTIAL_PANEL_STORE_URL="https://store.example.com/")
    def test_tab_goes_to_the_store_once_it_has_an_address(self):
        page = self.client.get(reverse("store"))
        self.assertRedirects(
            page, "https://store.example.com/", fetch_redirect_response=False
        )
