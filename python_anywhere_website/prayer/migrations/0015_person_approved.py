from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("prayer", "0014_inboundsmsmessage_read_by_and_more")]

    operations = [
        # Only the rows present at migration time get the one-time True default.
        migrations.AddField(
            model_name="person",
            name="approved",
            field=models.BooleanField(default=True),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="person",
            name="approved",
            field=models.BooleanField(
                default=False,
                help_text="Admin approval is required for all Prayer messages. SMS consent is separate.",
            ),
        ),
    ]