"""
Kits shown on the Store page until the Partial Panel store is hosted.

The store itself, in ``partial_panel``, has its own list in
``shop/catalogue/kits.py``. Change both when adding an aircraft or style.
"""

AIRCRAFT = ["Cessna 172S", "Piper PA-28"]

STYLES = [
    {
        "name": "Classic",
        "art": "classic",
        "description": "Round dials with needles, like a traditional six-pack.",
    },
    {
        "name": "Round Glass",
        "art": "round",
        "description": "Electronic instruments drawn in a round face.",
    },
    {
        "name": "Flat Glass",
        "art": "flat",
        "description": "Square electronic flight display and heading indicator.",
    },
    {
        "name": "Mixed",
        "art": "mixed",
        "description": "Glass and classic instruments side by side.",
    },
]
