from django.urls import path
from django.views.generic import TemplateView

from . import views

app_name = "fs2020"

urlpatterns = [
    path(
        "briefing-room/",
        TemplateView.as_view(
            template_name="fs2020/briefing_room.html",
            extra_context={"title": "The Briefing Room"},
        ),
        name="briefing_room",
    ),
    path(
        "maintenance-hangar/",
        TemplateView.as_view(
            template_name="fs2020/maintenance_hangar.html",
            extra_context={"title": "Maintenance Hangar"},
        ),
        name="maintenance_hangar",
    ),
    path("", views.index, name="index"),
    path("index", views.index, name="index"),
    path("flights", views.flights, name="flights"),
    path("flights/<str:n_number>", views.flights, name="flights"),
    path("notams", views.notams, name="notams"),
    path("aircraft/add/", views.aircraft_add, name="aircraft_add"),
    path("aircraft/<int:pk>/edit/", views.aircraft_edit, name="aircraft_edit"),
    path("api/metar/", views.metar_api, name="metar_api"),
    path("o2-calculator/", views.o2_calculator, name="o2_calculator"),
    path("rudder-calculator/", views.rudder_calculator, name="rudder_calculator"),
]
