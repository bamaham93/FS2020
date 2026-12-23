from django.apps import AppConfig


class StoreConfig(AppConfig):
    """Connects the Partial Panel store in ``partial_panel/shop`` to this site."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "store"
