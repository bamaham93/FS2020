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

# Starter parts: stock number, name, description. Loaded once; after that,
# manage them in the dashboard.
PARTS = {
    "airspeed": (
        "PART-AIRSPEED-CLASSIC",
        "Airspeed indicator",
        "Round dial with the aircraft's speed markings.",
    ),
    "attitude": (
        "PART-ATTITUDE-CLASSIC",
        "Attitude indicator",
        "Shows pitch and bank against the horizon.",
    ),
    "altimeter": (
        "PART-ALTIMETER-CLASSIC",
        "Altimeter",
        "Round dial with an adjustable pressure setting.",
    ),
    "turn": (
        "PART-TURN-CLASSIC",
        "Turn coordinator",
        "Shows rate of turn and whether the turn is coordinated.",
    ),
    "heading": (
        "PART-HEADING-CLASSIC",
        "Heading indicator",
        "Compass card with a heading bug.",
    ),
    "vertical": (
        "PART-VERTICAL-CLASSIC",
        "Vertical speed indicator",
        "Shows how fast the aircraft is climbing or descending.",
    ),
    "round-attitude": (
        "PART-ATTITUDE-ROUND",
        "Round glass attitude display",
        "Electronic attitude instrument drawn in a round face.",
    ),
    "round-hsi": (
        "PART-HSI-ROUND",
        "Round glass HSI",
        "Heading and course guidance drawn in a round face.",
    ),
    "flat-flight": (
        "PART-FLIGHT-FLAT",
        "Flat glass flight display",
        "Attitude, airspeed and altitude on one square screen.",
    ),
    "flat-heading": (
        "PART-HEADING-FLAT",
        "Flat glass heading indicator",
        "Heading and course guidance on a square screen.",
    ),
}

STYLE_PARTS = {
    "Classic": ["airspeed", "attitude", "altimeter", "turn", "heading", "vertical"],
    "Round Glass": ["round-attitude", "round-hsi"],
    "Flat Glass": ["flat-flight", "flat-heading"],
    # Round glass in the middle, with classic instruments around it.
    "Mixed": [
        "round-attitude",
        "round-hsi",
        "airspeed",
        "altimeter",
        "turn",
        "vertical",
    ],
}
