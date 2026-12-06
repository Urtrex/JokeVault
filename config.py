"""Shared configuration for the JokeVault web application.

Keeping paths and category definitions in one place means the Flask routes,
the API service and the JSON storage all agree on the same values.
"""

from pathlib import Path
import logging

# All paths are resolved relative to this file so the app works no matter
# from which directory the Flask server is started.
BASE_DIR = Path(__file__).resolve().parent
FAVORITES_FILE = BASE_DIR / "favorites.json"
LOG_FILE = BASE_DIR / "app.log"

# JokeAPI categories mapped to the exact values the external API expects.
JOKEAPI_CATEGORIES = {
    "misc": "Misc",
    "programming": "Programming",
    "pun": "Pun",
    "spooky": "Spooky",
    "christmas": "Christmas",
    "dark": "Dark",
}

# Human friendly labels used by the web interface.
CATEGORY_LABELS = {
    "dad-jokes": "Dad jokes",
    "misc": "Misc",
    "programming": "Programming",
    "pun": "Pun",
    "spooky": "Spooky",
    "christmas": "Christmas",
    "dark": "Dark",
}

# Every category that can be fetched, searched and stored.
ALL_CATEGORIES = list(CATEGORY_LABELS.keys())


def category_label(category):
    """Return a readable label for a category key."""
    return CATEGORY_LABELS.get(category, str(category).replace("-", " ").title())


def configure_logging():
    """Configure application-wide logging to app.log (same format as before)."""
    if logging.getLogger().handlers:
        return

    logging.basicConfig(
        filename=str(LOG_FILE),
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
    )
