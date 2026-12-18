# Isolated WebSocket pilot

This is a standalone Django + Channels application for synthetic data only. It
is not mounted in the website's normal WSGI or ASGI app, does not pick up its
settings, and does not use its database. No change to the existing site or its
deployment is required. Do not share the token, use live data, or install the
pilot dependencies into the live website's environment.

```sh
python -m pip install -r bridge_pilot/requirements.txt
# Set BRIDGE_PILOT_ENABLE=1, BRIDGE_PILOT_TOKEN to a random ASCII secret,
# and BRIDGE_PILOT_DB to an absolute path in a private pilot-only directory.
python -m uvicorn bridge_pilot.asgi:application --host 127.0.0.1 --port 8765 --ws-max-size 4096
```

Normal HTTP responds at `/health/`; the authenticated native-client socket
is at `/ws/pilot/`. Authenticated GET `/receipt/<id>/` confirms stored message
metadata without exposing the payload. A separate hosting test must use wss with TLS, its own
hostname and process, and an explicit `BRIDGE_PILOT_HOSTS` value. Host deployment,
permission review, and any general integration are deliberately not part of
this change.

The pilot supports one authenticated peer and one server process. It stores
the synthetic request and result together before returning a receipt. The
result is a separate acknowledged message. Each result is retried at most
six times, unless acknowledged or permanently rejected, with retry state
preserved in SQLite. Exhausted rows stay in the isolated outbox for inspection.
As this pilot has no cleanup or operator UI, use a fresh state file for
each independent trial and dispose of the pilot state when finished.

Run the pilot checks explicitly in the pilot environment:

```sh
python -m unittest -v bridge_pilot.pilot_checks
```

Normal site test discovery does not load these checks or require the pilot dependencies.
