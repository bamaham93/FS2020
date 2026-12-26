from django.http import JsonResponse
from django.shortcuts import render
from .models import Job, Technology
from .forms import ContactMeForm

try:
    from logic.queries import JobQueries
except ModuleNotFoundError:
    # Provide a safe fallback implementation using the local ORM so the
    # resume views continue to work when `logic.queries` isn't available
    # (e.g., in minimal dev setups).
    class JobQueries:
        @staticmethod
        def get_aviation_jobs():
            return Job.objects.filter(aviation=True).order_by("-start_date")

        @staticmethod
        def get_tech_jobs():
            return Job.objects.filter(aviation=False).order_by("-start_date")


# Create your views here.
def index(request):
    context = {}
    return render(request, "resume/index.html", context)


def aviation(request):
    """
    Display aviation related education, work experience, and highlights.
    """
    context = {
        # 'aviation_jobs': Job.objects.filter(aviation=True).order_by("-start_date")
        "aviation_jobs": JobQueries.get_aviation_jobs()
    }
    return render(request, "resume/aviation_experience.html", context)


def tech(request):
    """
    Tech resume, related experience, and highlights.
    """
    context = {
        "technologies": Technology.objects.all().order_by("-start_date"),
        # 'jobs': Job.objects.all().filter(aviation=False).order_by('-start_date')
        "jobs": JobQueries.get_tech_jobs(),
    }
    return render(request, "resume/tech_experience.html", context)


def contact_me(request):
    """ """
    form = ContactMeForm()
    context = {"form": form}
    if request.method == "POST":
        form = ContactMeForm(request.POST)
        if form.is_valid():
            form.save()
    return render(request, "resume/contact_me.html", context)


def prop_sync_reference(request):
    """Present a non-persistent, explicitly scoped measurement worksheet."""
    from .prop_sync import ICA_PDF, ICA_URL, READINGS, PropSyncForm, expected_reading

    form = PropSyncForm(request.POST if request.method == "POST" else None)
    evaluated = form.is_bound and form.is_valid()
    results, phase_detail = form.results() if evaluated else ([], "")
    if request.method == "POST" and request.headers.get("Accept") == "application/json":
        return JsonResponse(
            {
                "valid": bool(evaluated),
                "rows": [
                    {key: value for key, value in row.items() if key != "reading"}
                    | {"key": row["reading"].key}
                    for row in results
                ],
                "phase_detail": phase_detail,
                "errors": form.errors.get_json_data(),
            }
        )
    results_by_key = {item["reading"].key: item for item in results}
    displayed_configuration = {
        key: form[key].value()
        for key in ("configuration", "left_coil_type", "right_coil_type")
    }
    rows = []
    for reading in READINGS:
        row = results_by_key.get(
            reading.key,
            {"expected": expected_reading(reading, displayed_configuration)},
        )
        rows.append(
            {
                **row,
                "reading": reading,
                "field": form[reading.key],
                "unit": (
                    form[reading.key + "_unit"] if reading.kind != "voltage" else None
                ),
            }
        )
    return render(
        request,
        "resume/prop_sync_reference.html",
        {
            "title": "Prop sync reference worksheet",
            "form": form,
            "power_groups": [
                {
                    "label": "Power off · Resistance",
                    "rows": [row for row in rows if row["reading"].kind != "voltage"],
                },
                {
                    "label": "Power on · DC voltage",
                    "rows": [row for row in rows if row["reading"].kind == "voltage"],
                },
            ],
            "evaluated": evaluated,
            "phase_detail": phase_detail,
            "ica_url": ICA_URL,
            "ica_pdf": ICA_PDF,
        },
    )
