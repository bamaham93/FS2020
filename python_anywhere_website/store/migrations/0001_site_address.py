from django.db import migrations

ADDRESS = "www.jacob-mcgowin.us"


def set_address(apps, schema_editor):
    """
    Give the sites framework this site's address.

    Oscar needs that framework, which starts out as example.com and would put
    that in the links of password-reset emails.
    """
    Site = apps.get_model("sites", "Site")
    Site.objects.update_or_create(
        pk=1, defaults={"domain": ADDRESS, "name": "Jacob McGowin"}
    )


class Migration(migrations.Migration):
    dependencies = [("sites", "0002_alter_domain_unique")]

    operations = [migrations.RunPython(set_address, migrations.RunPython.noop)]
