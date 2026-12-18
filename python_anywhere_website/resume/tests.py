from datetime import date

from django.test import TestCase
from django.urls import reverse

from resume.models import Job, Technology


class ProfessionalPositioningTests(TestCase):
    def test_home_leads_with_the_two_lanes_and_keeps_the_archive(self):
        response = self.client.get("/", follow=True)
        self.assertContains(
            response, "Clear communication. Systems that work in practice."
        )
        self.assertContains(response, "Audio/Visual Communications")
        self.assertContains(response, "Operations, Process &amp; Systems")
        self.assertContains(response, f"{reverse('resume:tech')}#av-communications")
        self.assertContains(response, f"{reverse('resume:tech')}#operations-systems")
        self.assertContains(response, reverse("fs2020:index"))
        self.assertContains(response, "Read Field Notes")

    def test_resume_landing_preserves_contact_and_aviation(self):
        response = self.client.get(reverse("resume:index"))
        self.assertContains(response, "Work &amp; experience")
        self.assertNotContains(response, "Python Developer")
        self.assertContains(response, reverse("resume:aviation"))
        self.assertContains(response, reverse("resume:contact-me"))

    def test_experience_renders_both_lanes_without_admin_records(self):
        response = self.client.get(reverse("resume:tech"))
        self.assertContains(response, 'id="av-communications"')
        self.assertContains(response, 'id="operations-systems"')
        self.assertContains(response, "scene by scene")
        self.assertContains(response, "visualizing truck loads")
        self.assertNotContains(response, 'id="work-record-heading"')

    def test_existing_admin_records_still_render_as_supporting_evidence(self):
        Job.objects.create(
            title="Operations lead",
            company="Example Store",
            start_date=date(2024, 1, 1),
            is_current=True,
            aviation=False,
            notes="Coordinate receiving and sales.\nDocument handoffs.",
        )
        Job.objects.create(
            title="Aviation mechanic",
            company="Example Hangar",
            start_date=date(2020, 1, 1),
            is_current=False,
            aviation=True,
        )
        Technology.objects.create(
            name="Example mixer", short_description="Separate room and recording mixes"
        )
        response = self.client.get(reverse("resume:tech"))
        self.assertContains(response, "Operations lead")
        self.assertContains(response, "Document handoffs.")
        self.assertContains(response, "Example mixer")
        self.assertNotContains(response, "Aviation mechanic")
        self.assertContains(
            self.client.get(reverse("resume:aviation")), "Aviation mechanic"
        )
