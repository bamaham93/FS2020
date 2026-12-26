from bs4 import BeautifulSoup
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class PrayerNavigationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.member = User.objects.create_user(username="navigation-member")
        cls.staff = User.objects.create_user(username="navigation-staff", is_staff=True)

    def check_navigation(self, response, staff=False):
        self.assertEqual(response.status_code, 200)
        page = BeautifulSoup(response.content, "html.parser")
        nav = page.find("nav", attrs={"aria-label": "Prayer navigation"})
        self.assertIsNotNone(nav)
        toggle = nav.select_one("button.navbar-toggler")
        self.assertEqual(toggle.get("type"), "button")
        self.assertEqual(toggle.get("data-bs-toggle"), "collapse")
        self.assertEqual(toggle.get("data-bs-target"), "#prayerNavbar")
        self.assertEqual(toggle.get("aria-controls"), "prayerNavbar")
        self.assertEqual(toggle.get("aria-expanded"), "false")
        self.assertTrue(toggle.get("aria-label"))
        self.assertFalse(toggle.has_attr("data-toggle"))
        self.assertFalse(toggle.has_attr("data-target"))
        self.assertEqual(len(page.select("#prayerNavbar")), 1)
        self.assertIn("collapse", nav.select_one("#prayerNavbar")["class"])
        self.assertEqual(nav.select_one(".navbar-brand")["href"], reverse("prayer:index"))
        links = {a.get_text(strip=True): a["href"] for a in nav.select(".nav-link")}
        for label, name in (("Home", "index"), ("Groups", "groups"),
                            ("Prayer Requests", "prayer_requests"), ("People", "people")):
            self.assertEqual(links[label], reverse("prayer:" + name))
        for label, name in (("Messages", "prayer:message_list"),
                            ("Admin", "admin:index"), ("Inbound SMS", "prayer:inbound_messages")):
            if staff:
                self.assertEqual(links[label], reverse(name))
            else:
                self.assertNotIn(label, links)
        self.assertIn("bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js", str(page))

    def test_public_navigation_for_anonymous_member_and_staff(self):
        for user in (None, self.member, self.staff):
            self.client.logout()
            if user:
                self.client.force_login(user)
            for name in ("index", "public_signup", "people"):
                with self.subTest(user=user, page=name):
                    self.check_navigation(self.client.get(reverse("prayer:" + name)),
                                          staff=bool(user and user.is_staff))

    def test_staff_pages_retain_navigation(self):
        self.client.force_login(self.staff)
        for name in ("message_list", "new_message", "groups", "prayer_requests", "inbound_messages"):
            with self.subTest(page=name):
                self.check_navigation(self.client.get(reverse("prayer:" + name)), staff=True)
