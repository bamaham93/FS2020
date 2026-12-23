# Partial Panel store

The shop and the books for Partial Panel. It uses Django-Oscar for the catalogue
and orders, and Django-Ledger for bookkeeping.

This is a separate project from the personal site next door. It has its own
settings, database, logins and requirements. Nothing here is hosted yet.

## Run it locally

Needs Python 3.12 or later. From this folder, in a new virtual environment:

```
pip install -r requirements.txt
export PARTIAL_PANEL_DEBUG=1        # PowerShell: $env:PARTIAL_PANEL_DEBUG = "1"
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_books <your username>
python manage.py load_kits --show-all
python manage.py runserver 8001
```

| Page | Address |
| --- | --- |
| Store | http://localhost:8001/ |
| Orders and products | http://localhost:8001/dashboard/ |
| Books (superusers only) | http://localhost:8001/books/ |

Run the tests with `python manage.py test`.

## Kits

Aircraft, styles and prices live in `shop/catalogue/kits.py`. After a change, run
`python manage.py load_kits`. It adds new kits and updates prices. It keeps
titles and descriptions edited in the dashboard.

New kits stay hidden until they have been tested:

```
python manage.py load_kits --show "Cessna 172S"
```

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

On the personal site, set `PARTIAL_PANEL_STORE_URL` to send the Store tab here.
