from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django_ledger.models import EntityModel

from books.chart import ACCOUNTS

BUSINESS = "Partial Panel"
LEDGERS = {"general": "General", "store-sales": "Store sales"}


class Command(BaseCommand):
    help = "Create Partial Panel's books, on a cash basis. Safe to run again."

    def add_arguments(self, parser):
        parser.add_argument(
            "owner", help="Username of the superuser who owns the books."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        owner = (
            get_user_model()
            .objects.filter(username=options["owner"], is_superuser=True)
            .first()
        )
        if owner is None:
            raise CommandError(
                f"No superuser named '{options['owner']}'. Run createsuperuser first."
            )

        business = EntityModel.objects.filter(name=BUSINESS).first()
        if business is None:
            business = EntityModel.create_entity(
                name=BUSINESS, use_accrual_method=False, admin=owner, fy_start_month=1
            )
        if not business.has_default_coa():
            business.create_chart_of_accounts(
                assign_as_default=True, commit=True, coa_name="Partial Panel accounts"
            )

        existing = set(
            business.get_default_coa_accounts(active=False).values_list(
                "code", flat=True
            )
        )
        added = 0
        for code, name, role, balance in ACCOUNTS:
            if code not in existing:
                business.create_account(
                    code=code, name=name, role=role, balance_type=balance, active=True
                )
                added += 1

        for reference, name in LEDGERS.items():
            if not business.ledgermodel_set.filter(ledger_xid=reference).exists():
                business.create_ledger(name=name, ledger_xid=reference, posted=True)

        self.stdout.write(self.style.SUCCESS(f"Books ready; {added} accounts added."))
