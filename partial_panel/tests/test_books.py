from datetime import datetime, timezone
from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.test import TestCase
from django_ledger.models import EntityModel, TransactionModel

from books.chart import ACCOUNTS


class BooksAccessTests(TestCase):
    PAGES = ("/books/", "/books/home/my-dashboard/", "/books/entity/create/")

    def sign_in(self, **flags):
        user = get_user_model().objects.create_user("someone", password="x", **flags)
        self.client.force_login(user)

    def test_visitors_are_sent_to_the_admin_login(self):
        for url in (*self.PAGES, "/books/auth/login/"):
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertEqual(page.status_code, 302)
                self.assertTrue(page.url.startswith("/admin/login/"))

    def test_customers_are_refused(self):
        self.sign_in()
        for url in self.PAGES:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url).status_code, 403)

    def test_store_staff_are_refused(self):
        self.sign_in(is_staff=True)
        self.assertEqual(self.client.get(self.PAGES[1]).status_code, 403)

    def test_owner_is_allowed(self):
        self.sign_in(is_staff=True, is_superuser=True)
        for url in self.PAGES[1:]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)


class SetupBooksTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_superuser("owner", password="x")
        cls.setup()
        cls.business = EntityModel.objects.get(name="Partial Panel")

    @staticmethod
    def setup(owner="owner"):
        call_command("setup_books", owner, stdout=StringIO())

    def accounts(self):
        return {
            account.code: account
            for account in self.business.get_default_coa_accounts(active=True)
        }

    def post_entry(self, day, description, *rows):
        accounts = self.accounts()
        self.business.commit_txs(
            je_timestamp=datetime(2026, 12, day, 12, tzinfo=timezone.utc),
            je_ledger_model=self.business.ledgermodel_set.get(ledger_xid="store-sales"),
            je_posted=True,
            je_desc=description,
            je_txs=[
                {
                    "account": accounts[code],
                    "amount": Decimal(amount),
                    "tx_type": side,
                    "description": description,
                }
                for code, amount, side in rows
            ],
        )

    def balance(self, code):
        return sum(
            entry.amount if entry.tx_type == "debit" else -entry.amount
            for entry in TransactionModel.objects.filter(account__code=code)
        )

    def test_running_again_adds_nothing(self):
        self.setup()
        self.assertEqual(EntityModel.objects.count(), 1)
        self.assertEqual(self.business.ledgermodel_set.count(), 2)
        self.assertEqual(set(self.accounts()), {code for code, *_ in ACCOUNTS})

    def test_owner_must_be_a_superuser(self):
        get_user_model().objects.create_user("customer", password="x")
        with self.assertRaises(CommandError):
            self.setup("customer")

    def test_sale_fee_payout_and_refund_balance(self):
        self.post_entry(
            1, "Sale", ("1050", "77.00", "debit"), ("4010", "77.00", "credit")
        )
        self.post_entry(2, "Fee", ("6010", "2.53", "debit"), ("1050", "2.53", "credit"))
        self.post_entry(
            3, "Payout", ("1010", "74.47", "debit"), ("1050", "74.47", "credit")
        )
        self.assertEqual(self.balance("1050"), 0)
        self.post_entry(
            4, "Refund", ("4020", "77.00", "debit"), ("1050", "77.00", "credit")
        )
        self.assertEqual(self.balance("4010") + self.balance("4020"), 0)
        self.assertEqual(sum(self.balance(code) for code, *_ in ACCOUNTS), 0)

    def test_unbalanced_entry_is_refused(self):
        with self.assertRaises(ValidationError):
            self.post_entry(
                5, "Typo", ("1010", "10.00", "debit"), ("4010", "9.00", "credit")
            )

    def test_business_pages_open_for_the_owner(self):
        self.client.force_login(self.owner)
        slug = self.business.slug
        for url in (
            f"/books/entity/{slug}/dashboard/",
            f"/books/ledger/{slug}/list/visible/",
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url, follow=True).status_code, 200)
