"""Joke retrieval logic.

This module contains the HTTP/API logic that used to live in ``api_storage.py``.
All terminal output (``rich`` panels, ``input()``) has been removed so the
functions can be reused by the Flask backend.

Every function returns a normalised joke dictionary:

    {
        "id": str,
        "setup": str,          # the part that is always visible
        "punchline": str|None, # hidden in the UI until the user reveals it
        "joke": str,           # setup + punchline combined (legacy format)
        "category": str,       # e.g. "programming" or "dad-jokes"
        "source": str,         # "icanhazdadjoke" or "jokeapi"
        "type": str,           # "single" or "twopart"
    }
"""

import logging
import random

import requests

from config import JOKEAPI_CATEGORIES

# Message shown when an external API is temporarily unavailable.
TEMPORARY_ISSUE_MESSAGE = (
    "Temporary Connection Issue\n"
    "We are having trouble reaching the servers right now.\n"
    "This usually happens when the server is under maintenance or "
    "receiving too many requests.\n"
    "Please try again later."
)

# Returned when every joke the API offered was already seen this session.
NO_NEW_JOKES = object()


def _temporary_issue_joke(category, source):
    """Build the placeholder joke returned for HTTP 503 responses."""
    return {
        "id": "N/A",
        "setup": TEMPORARY_ISSUE_MESSAGE,
        "punchline": None,
        "joke": TEMPORARY_ISSUE_MESSAGE,
        "category": category,
        "source": source,
        "type": "single",
    }


def _normalise_dad_joke(data):
    """Convert a icanhazdadjoke response into the normalised joke shape."""
    text = data.get("joke", "")
    return {
        "id": data.get("id"),
        "setup": text,
        "punchline": None,
        "joke": text,
        "category": "dad-jokes",
        "source": "icanhazdadjoke",
        "type": "single",
    }


def _normalise_jokeapi_joke(data, requested_category):
    """Convert a JokeAPI response into the normalised joke shape.

    JokeAPI returns either a ``single`` joke or a ``twopart`` joke with a
    ``setup`` and a ``delivery``. Splitting them lets the frontend hide the
    punchline until the user clicks "Reveal punchline".
    """
    if data.get("type") == "single":
        setup = data.get("joke", "")
        punchline = None
        full_joke = setup
        joke_type = "single"
    else:
        setup = data.get("setup", "")
        punchline = data.get("delivery", "")
        full_joke = f"{setup}\n\n{punchline}"
        joke_type = "twopart"

    return {
        "id": str(data.get("id")),
        "setup": setup,
        "punchline": punchline,
        "joke": full_joke,
        "category": str(data.get("category", requested_category)).lower(),
        "source": "jokeapi",
        "type": joke_type,
    }


def category_dadjokes():
    """Fetch one random dad joke from icanhazdadjoke.com."""
    dad_url = "https://icanhazdadjoke.com/"
    headers = {"Accept": "application/json"}

    try:
        response = requests.get(dad_url, headers=headers, timeout=5)

        if response.status_code == 200:
            joke = _normalise_dad_joke(response.json())
            logging.info("Dad joke successfully retrieved")
            return joke

        logging.error(
            "HTTP-error with the Icanhazdadjoke API. Statuscode: %s",
            response.status_code,
        )
        if response.status_code == 503:
            return _temporary_issue_joke("dad-jokes", "icanhazdadjoke")

    except requests.exceptions.RequestException as error:
        logging.error("Network error occurred: %s", error)

    return None


def category_jokeapi_jokes(category):
    """Fetch one random joke from JokeAPI for the given category."""
    jokeapi_url = f"https://v2.jokeapi.dev/joke/{category}"

    try:
        response = requests.get(jokeapi_url, timeout=5)

        if response.status_code == 200:
            data = response.json()

            if data.get("error"):
                logging.error(
                    "JokeAPI returned an internal error for category '%s'", category
                )
                return None

            joke = _normalise_jokeapi_joke(data, category)
            logging.info(
                "Joke successfully retrieved from JokeAPI for category: '%s'",
                category,
            )
            return joke

        logging.error("HTTP-error with JokeAPI. Statuscode: %s", response.status_code)
        if response.status_code == 503:
            return _temporary_issue_joke(str(category).lower(), "jokeapi")

    except requests.exceptions.RequestException as error:
        logging.error("Network error occurred: %s", error)

    return None


def fetch_dad_joke_by_keyword(keyword):
    """Search icanhazdadjoke for a joke containing the given keyword."""
    search_url = "https://icanhazdadjoke.com/search"
    headers = {"Accept": "application/json"}
    params = {"term": keyword}

    try:
        response = requests.get(search_url, headers=headers, params=params, timeout=5)

        if response.status_code == 200:
            results = response.json().get("results", [])

            if results:
                joke = _normalise_dad_joke(random.choice(results))
                logging.info(
                    "Dad joke successfully retrieved for search term: '%s'", keyword
                )
                return joke

            logging.info("No results found for search term: '%s'", keyword)
            return None

        logging.error(
            "HTTP-error with the Icanhazdadjoke API. Statuscode: %s",
            response.status_code,
        )

    except requests.exceptions.RequestException as error:
        logging.error(
            "Network error while retrieving search term '%s': %s", keyword, error
        )

    return None


def fetch_jokeapi_joke_by_keyword(keyword):
    """Search JokeAPI (all supported categories) for a joke with a keyword."""
    search_url = (
        "https://v2.jokeapi.dev/joke/Misc,Programming,Pun,Spooky,Christmas"
    )
    params = {"contains": keyword}

    try:
        response = requests.get(search_url, params=params, timeout=5)

        if response.status_code == 200:
            data = response.json()

            if data.get("error"):
                logging.error(
                    "JokeAPI returned an error for search term: '%s'", keyword
                )
                return None

            joke = _normalise_jokeapi_joke(data, "")
            logging.info(
                "Joke successfully retrieved from JokeAPI for search term: '%s'",
                keyword,
            )
            return joke

        if response.status_code in (400, 404):
            logging.info("No JokeAPI results found for search term: '%s'", keyword)
            return None

        logging.error(
            "HTTP-error with JokeAPI search. Statuscode: %s", response.status_code
        )
        if response.status_code == 503:
            return _temporary_issue_joke("misc", "jokeapi")

    except requests.exceptions.RequestException as error:
        logging.error(
            "Network error while searching JokeAPI for '%s': %s", keyword, error
        )

    return None


def get_new_joke(
    category,
    previous_joke=None,
    keyword=None,
    excluded_ids=None,
    max_attempts=20,
):
    """Fetch a joke that has not been shown yet this session.

    ``category`` can be a regular category (``"dad-jokes"``, ``"programming"``,
    ...) or one of the keyword pseudo-categories used by the CLI
    (``"keyword-dad"`` and ``"keyword-jokeapi"``).

    ``excluded_ids`` contains every joke id the user has already seen. The
    function retries until it finds an unseen joke. When all attempts return
    an id from that set, ``NO_NEW_JOKES`` is returned so the web layer can
    tell the user there is nothing new instead of showing a duplicate.
    """
    previous_id = previous_joke.get("id") if previous_joke else None
    excluded = {str(joke_id) for joke_id in (excluded_ids or []) if joke_id}
    if previous_id is not None:
        excluded.add(str(previous_id))

    joke = None
    for _ in range(max_attempts):
        if category in JOKEAPI_CATEGORIES:
            joke = category_jokeapi_jokes(JOKEAPI_CATEGORIES[category])
        elif category == "dad-jokes":
            joke = category_dadjokes()
        elif category == "keyword-dad":
            joke = fetch_dad_joke_by_keyword(keyword)
        elif category == "keyword-jokeapi":
            joke = fetch_jokeapi_joke_by_keyword(keyword)
        else:
            logging.error("Unknown category selected in get_new_joke: '%s'", category)
            return None

        if joke is None:
            return None

        joke_id = joke.get("id")
        if joke_id in (None, "N/A"):
            return joke

        if str(joke_id) not in excluded:
            return joke

        logging.info(
            "Duplicate joke ID '%s' returned, retrying for an unseen joke.",
            joke_id,
        )

    logging.info(
        "No unseen jokes found for category '%s' after %s attempts.",
        category,
        max_attempts,
    )
    return NO_NEW_JOKES
