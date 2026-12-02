"""Standalone dummy pilot; not imported by the site's normal ASGI/WSGI app."""
import os
from pathlib import Path

from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from django.urls import path

from .consumer import Pilot

if os.environ.get("BRIDGE_PILOT_ENABLE") != "1":
    raise RuntimeError("Bridge pilot is not enabled")
if os.environ.get("DJANGO_SETTINGS_MODULE", "bridge_pilot.settings") != "bridge_pilot.settings":
    raise RuntimeError("Bridge pilot requires its isolated Django settings")
token = os.environ.get("BRIDGE_PILOT_TOKEN", "")
if len(token) < 32:
    raise RuntimeError("Configure a separate random pilot token of at least 32 characters")
token.encode("ascii")
db = Path(os.environ["BRIDGE_PILOT_DB"])
if not db.is_absolute() or not db.parent.is_dir():
    raise RuntimeError("Use an absolute path in a private pilot-only directory")

os.umask(0o077)
os.environ["DJANGO_SETTINGS_MODULE"] = "bridge_pilot.settings"
application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": URLRouter([path("ws/pilot/", Pilot.as_asgi(token=token, db=db))]),
})
