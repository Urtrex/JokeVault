"""JSON storage for favourite jokes.

The functions here are the same favourites logic that used to live in
``api_storage.py`` (``load_favorites``, ``save_favorites``,
``delete_favorite_by_index``, ``clear_favorites``, ...). The storage format is
kept backwards compatible: old entries only need ``id``, ``joke`` and
``category``.

The web layer never touches the file directly; it always goes through this
module so logging and error handling stay in one place.
"""

import json
import logging
import os
import random

from config import ALL_CATEGORIES, FAVORITES_FILE, category_label


def _empty_favorites():
    """Return the default favourites structure with every category present."""
    return {category: [] for category in ALL_CATEGORIES}


def _split_joke_text(joke):
    """Derive setup/punchline for jokes stored in the old single-text format."""
    text = joke.get("joke", "")
    if "\n\n" in text:
        setup, punchline = text.split("\n\n", 1)
        return setup, punchline
    return text, None


def normalise_stored_joke(joke, category):
    """Return a copy of a stored joke with all fields the UI needs.

    Old favourites only have ``id``/``joke``/``category``. This helper fills in
    ``setup``, ``punchline``, ``source`` and ``type`` without modifying the
    data on disk.
    """
    stored = dict(joke)
    setup = stored.get("setup")
    punchline = stored.get("punchline")

    if setup is None:
        setup, derived_punchline = _split_joke_text(stored)
        if punchline is None:
            punchline = derived_punchline

    full_joke = stored.get("joke") or setup
    if punchline:
        full_joke = f"{setup}\n\n{punchline}"

    stored.update(
        {
            "id": str(stored.get("id")),
            "setup": setup,
            "punchline": punchline or None,
            "joke": full_joke,
            "category": stored.get("category") or category,
            "source": stored.get("source", "unknown"),
            "type": stored.get("type") or ("twopart" if punchline else "single"),
        }
    )
    return stored


def build_list_joke(favorites, category=None):
    """Flatten the favourites dictionary into a single list (or one category)."""
    jokes_to_show = []
    if category:
        jokes_to_show = favorites.get(category, [])
    else:
        for category_list in favorites.values():
            jokes_to_show.extend(category_list)
    return jokes_to_show


def load_favorites():
    """Load favourites from disk.

    Returns ``None`` when the file does not exist yet (matching the original
    CLI behaviour) or cannot be read.
    """
    if not FAVORITES_FILE.exists():
        return None

    try:
        with open(FAVORITES_FILE, "r", encoding="utf-8") as file:
            favorites = json.load(file)
    except (json.JSONDecodeError, OSError) as error:
        logging.error("Error reading favorites file: %s", error)
        return None

    if not isinstance(favorites, dict):
        logging.error("Favorites file does not contain a JSON object.")
        return None

    # Make sure every known category exists so the rest of the code can rely
    # on it. Unknown legacy/experimental categories are preserved.
    for category in ALL_CATEGORIES:
        favorites.setdefault(category, [])

    # Remove categories from an older version of the app.
    legacy_keys = [key for key in ("general", "knock-knock") if key in favorites]
    if legacy_keys:
        for key in legacy_keys:
            favorites.pop(key, None)
            logging.info(
                "Removed legacy official-API favorites category '%s'.", key
            )
        try:
            _write_favorites(favorites)
        except OSError as error:
            logging.error("Failed to migrate favorites file: %s", error)

    return favorites


def _write_favorites(favorites):
    """Write the favourites dictionary to disk as pretty-printed JSON."""
    with open(FAVORITES_FILE, "w", encoding="utf-8") as file:
        json.dump(favorites, file, indent=4)


def save_favorites(category, joke_data):
    """Save a joke to the favourites file.

    Returns a ``(success, message)`` tuple, exactly like the original CLI
    function.
    """
    if not joke_data or joke_data.get("id") in (None, "N/A"):
        logging.warning("Attempted to save an invalid joke.")
        return False, "Cannot save an invalid joke."

    storage_category = joke_data.get("category") or category
    if storage_category in ("keyword", "keyword-dad", "keyword-jokeapi"):
        storage_category = "dad-jokes"

    favorites = load_favorites()
    if favorites is None:
        favorites = _empty_favorites()

    favorites.setdefault(storage_category, [])

    existing_ids = [str(item.get("id")) for item in favorites[storage_category]]
    if str(joke_data["id"]) in existing_ids:
        logging.info(
            "Joke ID '%s' already saved in category '%s'.",
            joke_data["id"],
            storage_category,
        )
        return False, "This joke is already in your favorites!!"

    stored_joke = normalise_stored_joke(joke_data, storage_category)
    stored_joke["category"] = storage_category
    favorites[storage_category].append(stored_joke)

    try:
        _write_favorites(favorites)
        logging.info(
            "joke ID '%s' successfully saved to '%s'.",
            joke_data["id"],
            storage_category,
        )
        return True, "Joke saved successfully to favorites!!"
    except OSError as error:
        logging.error("Failed to save favorite joke: %s", error)
        return False, "Could not save joke due to file error."


def delete_favorite(joke_id, category=None):
    """Delete all entries with the given id (optionally within one category)."""
    favorites = load_favorites()
    if not favorites:
        return False, "No favorites file found."

    deleted = False
    for cat, item_list in favorites.items():
        if category and cat != category:
            continue

        filtered = [
            item for item in item_list if str(item.get("id")) != str(joke_id)
        ]
        if len(filtered) < len(item_list):
            favorites[cat] = filtered
            deleted = True

    if not deleted:
        return False, "Could not locate joke to delete."

    try:
        _write_favorites(favorites)
        logging.info("Deleted favorite joke ID '%s'.", joke_id)
        return True, f"Joke (ID: {joke_id}) has been removed!"
    except OSError as error:
        logging.error("Failed to delete favorite joke: %s", error)
        return False, "Could not save changes due to a file error."


def delete_favorite_by_index(index, category=None):
    """Delete a favourite by its position in the flattened (filtered) list."""
    favorites = load_favorites()
    if not favorites:
        return False, "No favorites file found."

    if category:
        pool = [(category, joke) for joke in favorites.get(category, [])]
    else:
        pool = [
            (cat, joke)
            for cat, items in favorites.items()
            for joke in items
        ]

    if index < 1 or index > len(pool):
        return False, f"Invalid number. Choose a number between 1 and {len(pool)}."

    target_category, target_joke = pool[index - 1]
    return delete_favorite(target_joke.get("id"), target_category)


def clear_favorites(category=None):
    """Delete the whole favourites file or only one category."""
    if not FAVORITES_FILE.exists():
        return False, "No favorites file exists."

    try:
        if category is None:
            os.remove(FAVORITES_FILE)
            logging.info("Entire favorites.json file deleted by user.")
            return True, "All favorite jokes and the storage file have been deleted!"

        favorites = load_favorites()
        if favorites and category in favorites:
            favorites[category] = []
            _write_favorites(favorites)
            logging.info("Cleared all jokes in category '%s'.", category)
            return True, f"All jokes in '{category}' have been deleted!"
        return False, f"No jokes found in '{category}'"
    except OSError as error:
        logging.error("Failed to clear favorites: %s", error)
        return False, f"Error clearing favorites: {error}"


def get_random_favorite_joke(category=None):
    """Return a random saved joke and a status message."""
    favorites = load_favorites()
    if not favorites:
        return None, "No saved jokes found."

    jokes_list = []
    if category:
        jokes_list = favorites.get(category, [])
        category_label_text = category
    else:
        for category_jokes in favorites.values():
            jokes_list.extend(category_jokes)
        category_label_text = "all categories"

    if not jokes_list:
        return None, f"No saved jokes found in '{category_label_text}'."

    random_joke = random.choice(jokes_list)
    logging.info(
        "Retrieved random favorite joke (ID: %s) from '%s'.",
        random_joke.get("id"),
        category_label_text,
    )
    return random_joke, "Random favorite retrieved successfully!"


def get_favorites_grouped(category=None):
    """Return favourites grouped per category with normalised jokes.

    This is the shape the frontend consumes: a list of
    ``{"category": ..., "label": ..., "jokes": [...]}`` objects.
    """
    favorites = load_favorites()
    if favorites is None:
        return []

    groups = []
    for cat, items in favorites.items():
        if category and cat != category:
            continue
        if not items:
            continue
        groups.append(
            {
                "category": cat,
                "label": category_label(cat),
                "jokes": [normalise_stored_joke(joke, cat) for joke in items],
            }
        )
    return groups
