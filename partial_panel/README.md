# Partial Panel store

The shop and the books for Partial Panel. It uses Django-Oscar for the catalogue
and orders, and Django-Ledger for bookkeeping.

This is a separate project from the personal site next door. It has its own
settings, database, logins and requirements. The personal site also runs the
code in `shop/` at `/store/`; the rest of this project is not hosted yet.

## Run it locally

Needs Python 3.12 or later. In PowerShell, from this folder, the first time:

```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PARTIAL_PANEL_DEBUG = "1"
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_books <your username>
python manage.py load_kits
python manage.py runserver 8001
```

After that, start it with:

```
.venv\Scripts\Activate.ps1
$env:PARTIAL_PANEL_DEBUG = "1"
python manage.py migrate
python manage.py runserver 8001
```

On Linux or a Mac, use `source .venv/bin/activate` and
`export PARTIAL_PANEL_DEBUG=1` instead.

| Page | Address |
| --- | --- |
| Store | http://localhost:8001/ |
| Dashboard: products and orders | http://localhost:8001/dashboard/ |
| Books (superusers only) | http://localhost:8001/books/ |

Run the tests with `python manage.py test`.

## Kits

Aircraft, styles and prices live in `shop/catalogue/kits.py`. After a change, run
`python manage.py load_kits`. It adds new kits and updates prices. It keeps
titles and descriptions edited in the dashboard.

New kits are listed as "Coming soon", with no price and no way to buy. Put an
aircraft on sale once it has been tested:

```
python manage.py load_kits --open "Cessna 172S"
```

To change one product, open it in the dashboard under Catalog > Products and
untick "Coming soon".

To add one by hand, open the dashboard, choose Catalog > Products, pick
"Software kit" and select New Product. Give it a title and at least one category.

This database is only on your computer. Change the live store at
`https://www.jacob-mcgowin.us/store/dashboard/`.

## What goes in a kit

Customers buy a kit. You build it from parts they never see on their own.

1. Create each part once: Catalog > Products, pick "Kit part", New Product. It
   needs only a title and a description.
2. Open a kit, choose "What's in this kit" and tick its parts.

The kit's page lists them. A part cannot be deleted while a kit uses it. The
first `load_kits` creates starter parts and never changes your choices after that.

## Checkout is closed

Oscar accepts orders without payment unless a project adds it. Checkout stays
closed in `shop/checkout/session.py` until Stripe is connected.

## Books

`setup_books` creates the accounts in `books/chart.py` on a cash basis. Correct a
mistake with a new entry, not by editing an old one.

## Never commit

The repository is public. Keep out paid software builds, printable files, Stripe
keys, passwords, customer records and any database.

## Settings for hosting

| Variable | Purpose |
| --- | --- |
| `PARTIAL_PANEL_SECRET_KEY` | Required unless debug is on |
| `PARTIAL_PANEL_ALLOWED_HOSTS` | Web addresses, separated by commas |
| `PARTIAL_PANEL_CSRF_TRUSTED_ORIGINS` | Same, starting with `https://` |
| `PARTIAL_PANEL_DB_PATH` | Database file, if not in this folder |
| `PARTIAL_PANEL_EMAIL_BACKEND`, `PARTIAL_PANEL_FROM_EMAIL` | Outgoing email |
