"""Flask entry point for JokeVault.

The Flask layer is deliberately thin: it only reads HTTP input, calls the
service modules and returns JSON. All joke retrieval lives in
``services/jokes_api.py`` and all favourites handling in
``services/storage.py``.

Run the app with:
    python app.py

Then open http://127.0.0.1:5000 in your browser.
"""

import logging
import random

from flask import Flask, jsonify, render_template, request

from config import (
    ALL_CATEGORIES,
    CATEGORY_LABELS,
    JOKEAPI_CATEGORIES,
    configure_logging,
)
from services import jokes_api, storage

configure_logging()

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Web interface
# ---------------------------------------------------------------------------


@app.get("/")
def index():
    """Render the single-page user interface."""
    categories = [
        {"key": key, "label": label} for key, label in CATEGORY_LABELS.items()
    ]
    logging.info("Web interface loaded by user.")
    return render_template(
        "index.html",
        categories=categories,
        category_labels=CATEGORY_LABELS,
    )


# ---------------------------------------------------------------------------
# Joke retrieval API
# ---------------------------------------------------------------------------


def _fetch_joke(category, keyword=None, exclude=None, seen=None):
    """Fetch an unseen joke, avoiding the current and previously shown IDs."""
    previous_joke = {"id": exclude} if exclude else None
    return jokes_api.get_new_joke(
        category,
        previous_joke=previous_joke,
        keyword=keyword,
        excluded_ids=seen,
    )


def _seen_ids():
    """Read the comma-separated list of already seen joke ids."""
    raw = request.args.get("seen") or ""
    return {part.strip() for part in raw.split(",") if part.strip()}


@app.get("/api/joke")
def api_joke():
    """Return one random joke, optionally filtered by category.

    Query parameters:
        category: "random" (default), "dad-jokes", "misc", "programming",
                  "pun", "spooky", "christmas" or "dark".
        exclude:  optional id of the currently shown joke, so "Another joke"
                  does not accidentally return the same one.
        seen:     optional comma-separated ids already shown this session.
    """
    requested = (request.args.get("category") or "random").strip().lower()
    exclude = request.args.get("exclude") or None
    seen = _seen_ids()

    if requested in ("random", "", "all"):
        category = random.choice(ALL_CATEGORIES)
    elif requested in ALL_CATEGORIES:
        category = requested
    else:
        return (
            jsonify({"success": False, "message": "Unknown category selected."}),
            400,
        )

    logging.info("User requested a joke in category '%s'.", category)
    joke = _fetch_joke(category, exclude=exclude, seen=seen)

    if joke is jokes_api.NO_NEW_JOKES:
        return (
            jsonify(
                {
                    "success": False,
                    "message": (
                        "No new jokes found in this category. You have "
                        "already seen all jokes offered this session. Try "
                        "another category or start a new session."
                    ),
                }
            ),
            404,
        )

    if joke is None:
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Could not retrieve a joke. Please try again.",
                }
            ),
            502,
        )

    return jsonify({"success": True, "joke": joke})


@app.get("/api/search")
def api_search():
    """Search for a joke by keyword.

    Query parameters:
        keyword: required search term.
        source:  "jokeapi" (default) or "dad".
        seen:    optional comma-separated ids already shown this session.
    """
    keyword = (request.args.get("keyword") or "").strip()
    source = (request.args.get("source") or "jokeapi").strip().lower()
    exclude = request.args.get("exclude") or None
    seen = _seen_ids()

    if not keyword:
        return (
            jsonify(
                {"success": False, "message": "Please enter a search term."}
            ),
            400,
        )

    if source == "dad":
        category = "keyword-dad"
    elif source == "jokeapi":
        category = "keyword-jokeapi"
    else:
        return (
            jsonify({"success": False, "message": "Unknown search source."}),
            400,
        )

    logging.info("User searched '%s' via '%s'.", keyword, source)
    joke = _fetch_joke(category, keyword=keyword, exclude=exclude, seen=seen)

    if joke is jokes_api.NO_NEW_JOKES:
        return (
            jsonify(
                {
                    "success": False,
                    "message": (
                        f"No new jokes found for '{keyword}'. You have already "
                        "seen all matching jokes this session."
                    ),
                }
            ),
            404,
        )

    if joke is None:
        return (
            jsonify(
                {
                    "success": False,
                    "message": f"No jokes found for '{keyword}'. Try another keyword.",
                }
            ),
            404,
        )

    return jsonify({"success": True, "joke": joke})


# ---------------------------------------------------------------------------
# Favourites API
# ---------------------------------------------------------------------------


@app.get("/api/favorites")
def api_get_favorites():
    """Return all favourites, grouped by category."""
    category = (request.args.get("category") or "").strip().lower() or None
    if category == "all":
        category = None

    if category and category not in ALL_CATEGORIES:
        return (
            jsonify({"success": False, "message": "Unknown category selected."}),
            400,
        )

    groups = storage.get_favorites_grouped(category)
    total = sum(len(group["jokes"]) for group in groups)
    return jsonify({"success": True, "groups": groups, "total": total})


@app.post("/api/favorites")
def api_save_favorite():
    """Save a joke (sent as JSON) to the favourites file."""
    payload = request.get_json(silent=True) or {}

    # Accept both {"joke": {...}, "category": "..."} and a raw joke object.
    if isinstance(payload.get("joke"), dict):
        joke = payload["joke"]
    else:
        joke = payload

    category = payload.get("category") or joke.get("category") or "misc"
    success, message = storage.save_favorites(category, joke)
    status = 200 if success else 409

    return jsonify({"success": success, "message": message}), status


@app.delete("/api/favorites/<joke_id>")
def api_delete_favorite(joke_id):
    """Remove a favourite joke by id."""
    category = (request.args.get("category") or "").strip().lower() or None
    success, message = storage.delete_favorite(joke_id, category)
    status = 200 if success else 404
    return jsonify({"success": success, "message": message}), status


@app.delete("/api/favorites")
def api_clear_favorites():
    """Clear all favourites, or only one category when ?category= is given."""
    category = (request.args.get("category") or "").strip().lower() or None
    success, message = storage.clear_favorites(category)
    status = 200 if success else 404
    return jsonify({"success": success, "message": message}), status


if __name__ == "__main__":
    # debug=True gives helpful error pages while developing locally.
    app.run(host="127.0.0.1", port=5000, debug=True)
