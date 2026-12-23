"""Partial Panel's accounts: code, name, Ledger role, normal balance."""

ACCOUNTS = [
    ("1010", "Bank", "asset_ca_cash", "debit"),
    ("1050", "Stripe balance", "asset_ca_recv", "debit"),
    ("2050", "Sales tax payable", "lia_cl_other", "credit"),
    ("3010", "Owner contributions", "eq_capital", "credit"),
    ("4010", "Software sales", "in_operational", "credit"),
    ("4020", "Refunds", "in_operational", "debit"),
    ("6010", "Stripe fees", "ex_regular", "debit"),
    ("6020", "Test equipment", "ex_regular", "debit"),
    ("6030", "Hosting and tools", "ex_regular", "debit"),
    ("6040", "Licenses and filing fees", "ex_regular", "debit"),
]
