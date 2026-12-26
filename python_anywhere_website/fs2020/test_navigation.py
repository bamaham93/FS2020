from bs4 import BeautifulSoup
from django.test import SimpleTestCase
from django.urls import resolve, reverse


class AviationNavigationTests(SimpleTestCase):
    def test_public_hubs_group_existing_tools(self):
        groups = {
            "briefing_room": [
                "fs2020:index",
                "fs2020:flights",
                "fs2020:notams",
                "fs2020:o2_calculator",
                "fs2020:aircraft_add",
            ],
            "maintenance_hangar": ["fs2020:rudder_calculator", "resume:prop-sync"],
        }
        for hub, tools in groups.items():
            with self.subTest(hub=hub):
                response = self.client.get(reverse("fs2020:" + hub))
                self.assertEqual(response.status_code, 200)
                page = BeautifulSoup(response.content, "html.parser")
                cards = page.select(".home-feature-grid a")
                self.assertEqual(
                    [a["href"] for a in cards], [reverse(name) for name in tools]
                )
                self.assertEqual(len(page.select('[aria-current="page"]')), 1)
                menu = page.select_one('[aria-labelledby="fs2020Dropdown"]')
                for name in [
                    "fs2020:briefing_room",
                    "fs2020:maintenance_hangar",
                    *groups["briefing_room"][:-1],
                    *groups["maintenance_hangar"],
                ]:
                    self.assertIsNotNone(menu.find("a", href=reverse(name)))
                toggle = page.select_one('[data-bs-target="#mainNav"]')
                self.assertEqual(toggle["aria-controls"], "mainNav")
                self.assertIn("collapse", page.select_one("#mainNav")["class"])

    def test_existing_public_routes_are_unchanged(self):
        for url, name in {
            "/fs2020/": "fs2020:index",
            "/fs2020/index": "fs2020:index",
            "/fs2020/flights": "fs2020:flights",
            "/fs2020/notams": "fs2020:notams",
            "/fs2020/o2-calculator/": "fs2020:o2_calculator",
            "/fs2020/rudder-calculator/": "fs2020:rudder_calculator",
            "/resume/aviation/prop-sync/": "resume:prop-sync",
        }.items():
            with self.subTest(url=url):
                self.assertEqual(resolve(url).view_name, name)
