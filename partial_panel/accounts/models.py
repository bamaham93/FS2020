from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Store customers and staff.

    Unchanged from Django's own user for now. Having our own model from the
    first migration lets us add fields later without a risky conversion.
    """
