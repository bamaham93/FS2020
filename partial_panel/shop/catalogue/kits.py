"""The kits on offer. Add an aircraft here, then run ``load_kits``."""

from decimal import Decimal

# Name customers see, and the code used in stock numbers.
AIRCRAFT = {
    "Cessna 172S": "C172S",
    "Piper PA-28": "PA28",
}

STYLES = {
    "Classic": {
        "code": "CLASSIC",
        "description": "Round dials with needles, like a traditional six-pack.",
    },
    "Round Glass": {
        "code": "ROUND",
        "description": "Electronic instruments drawn in a round face.",
    },
    "Flat Glass": {
        "code": "FLAT",
        "description": "Square electronic flight display and heading indicator.",
    },
    "Mixed": {
        "code": "MIXED",
        "description": "Glass and classic instruments side by side.",
    },
}

# Number of displays: price.
KIT_PRICES = {
    1: Decimal("39.00"),
    2: Decimal("58.00"),
    3: Decimal("77.00"),
}

EXTRA_DISPLAY_PRICE = Decimal("19.00")
