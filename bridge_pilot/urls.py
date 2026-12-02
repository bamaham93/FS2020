import hmac
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from django.http import HttpResponseNotFound, JsonResponse
from django.urls import path
from django.views.decorators.http import require_GET


@require_GET
def ready(request):
    return JsonResponse({"pilot": True}, headers={"Cache-Control": "no-store"})


@require_GET
def receipt(request, message_id):
    provided = request.headers.get("Authorization", "").encode("utf-8")
    expected = b"Bearer " + os.environ["BRIDGE_PILOT_TOKEN"].encode("ascii")
    if not hmac.compare_digest(provided, expected):
        return HttpResponseNotFound()
    path = Path(os.environ["BRIDGE_PILOT_DB"])
    if not path.is_file():
        return HttpResponseNotFound()
    with closing(sqlite3.connect(path)) as conn:
        table = conn.execute("SELECT 1 FROM sqlite_master WHERE name='inbox' AND type='table'")
        if table.fetchone() is None:
            return HttpResponseNotFound()
        row = conn.execute("SELECT result FROM inbox WHERE id=?", (str(message_id),)).fetchone()
    if row is None:
        return HttpResponseNotFound()
    return JsonResponse({"id": str(message_id), "stored": True, "result_id": row[0]},
                        headers={"Cache-Control": "no-store"})


urlpatterns = [path("health/", ready), path("receipt/<uuid:message_id>/", receipt)]
