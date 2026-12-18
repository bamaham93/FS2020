import os

SECRET_KEY = "dummy-pilot-not-for-site-use"
DEBUG = False
ALLOWED_HOSTS = os.environ.get("BRIDGE_PILOT_HOSTS", "localhost,127.0.0.1").split(",")
ROOT_URLCONF = "bridge_pilot.urls"
INSTALLED_APPS = []
MIDDLEWARE = []
