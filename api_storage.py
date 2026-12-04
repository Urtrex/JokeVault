from rich.console import Console
from rich.panel import Panel
import requests
import random
import logging
import json
import os

FAVORITES_FILE = "favorites.json"

JOKEAPI_CATEGORIES = {
    "misc": "Misc",
    "programming": "Programming",
    "pun": "Pun",
    "spooky": "Spooky",
    "christmas": "Christmas",
    "dark": "Dark",
}

CATEGORY_LABELS = {
    "dad-jokes": "DAD",
    "misc": "MISC",
    "programming": "PROGRAMMING",
    "pun": "PUN",
    "spooky": "SPOOKY",
    "christmas": "CHRISTMAS",
    "dark": "DARK",
}


def clear_screen():
    console.clear()


def category_dadjokes():
    dad_url = "https://icanhazdadjoke.com/"
    headers = {"Accept": "application/json"}

    try:
        response_dad = requests.get(dad_url, headers=headers, timeout=5)

        if response_dad.status_code == 200:
            data = response_dad.json()
            joke = {"id":data.get("id"),"joke":data.get("joke"),"category":"dad-jokes"}
            logging.info(f"Dad joke successfully retrieved")

        else:
            logging.error(f"HTTP-error with the Icanhazdadjoke API. Statuscode: {response_dad.status_code}")
            if response_dad.status_code == 503:
                joke = {"id": "N/A", "joke": (
                    f"Temporary Connection Issue\n"
                    f"We are having trouble reaching servers right now.\n"
                    f"This usually happens when the server is undergoing maintenance or "
                    f"receiving too many requests.\n"
                    f"Please try again later.")}
            else:
                joke = None

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error occurred: {e}")
        joke = None

    return joke


def category_jokeapi_jokes(category):
    jokeapi_url = f"https://v2.jokeapi.dev/joke/{category}"

    try:
        response = requests.get(jokeapi_url, timeout= 5)

        if response.status_code == 200:
            data = response.json()

            if data.get("error"):
                logging.error(f"JokeAPI returned an internal error for category '{category}'")
                joke = None
            else:
                if data.get("type") == "single":
                    full_joke = data.get("joke")
                else:
                    setup = data.get("setup", "")
                    delivery = data.get("delivery", "")
                    full_joke = f"{setup}\n\n{delivery}"

                joke = {"id": str(data.get("id")),
                        "joke": full_joke,
                        "category": str(data.get("category", category)).lower()}

                logging.info(f"Joke successfully retrieved from JokeAPI for category: '{category}'")

        else:
            logging.error(f"HTTP-error with JokeAPI. Statuscode: {response.status_code}")
            if response.status_code == 503:
                joke = {"id": "N/A", "joke": (
                    f"Temporary Connection Issue\n"
                    f"We are having trouble reaching servers right now.\n"
                    f"This usually happens when the server is undergoing maintenance or "
                    f"receiving too many requests.\n"
                    f"Please try again later.")}

            else:
                joke = None

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error occurred: {e}")
        joke = None

    return joke


def fetch_dad_joke_by_keyword(keyword):
    search_url = "https://icanhazdadjoke.com/search"
    headers = {"Accept": "application/json"}
    params = {"term": keyword}

    try:
        response_dad = requests.get(search_url, headers=headers, params=params, timeout=5)

        if response_dad.status_code == 200:
            data = response_dad.json()
            results = data.get("results",[])

            if results:
                select_joke = random.choice(results)
                joke = {"id":select_joke.get("id"),"joke":select_joke.get("joke"),"category":"dad-jokes"}
                logging.info(f"Dad joke successfully retrieved for search term: '{keyword}'")

            else:
                logging.info(f"No results found for search term: '{keyword}'")
                console.print(Panel(
                "=== DAD JOKES BY KEYWORD ===\n\n"
                f"No jokes found for search term: '{keyword}'",
                title="JOKEVAULT"))
                joke = None

        else:
            logging.error(f"HTTP-error with the Icanhazdadjoke API. Statuscode: {response_dad.status_code}")
            joke = None

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error while retrieving search term'{keyword}': {e}")
        joke = None

    return joke


def fetch_jokeapi_joke_by_keyword(keyword):
    search_url = "https://v2.jokeapi.dev/joke/Misc,Programming,Pun,Spooky,Christmas"
    params = {"contains": keyword}

    try:
        response = requests.get(search_url, params=params, timeout=5)

        if response.status_code == 200:
            data = response.json()

            if data.get("error"):
                logging.error(f"JokeAPI returned an error for search term: '{keyword}'")
                joke = None
            else:
                if data.get("type") == "single":
                    full_joke = data.get("joke")
                else:
                    setup = data.get("setup", "")
                    delivery = data.get("delivery", "")
                    full_joke = f"{setup}\n\n{delivery}"

                joke = {"id": str(data.get("id")),
                        "joke": full_joke,
                        "category": str(data.get("category", "")).lower()}

                logging.info(f"Joke successfully retrieved from JokeAPI for search term: '{keyword}'")

        elif response.status_code in (400, 404):
            logging.info(f"No JokeAPI results found for search term: '{keyword}'")
            console.print(Panel(
                "=== JOKEAPI SEARCH ===\n\n"
                f"No jokes found for search term: '{keyword}'",
                title="JOKEVAULT"))
            joke = None

        else:
            logging.error(f"HTTP-error with JokeAPI search. Statuscode: {response.status_code}")
            if response.status_code == 503:
                joke = {"id": "N/A", "joke": (
                    f"Temporary Connection Issue\n"
                    f"We are having trouble reaching servers right now.\n"
                    f"This usually happens when the server is undergoing maintenance or "
                    f"receiving too many requests.\n"
                    f"Please try again later.")}
            else:
                joke = None

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error while searching JokeAPI for '{keyword}': {e}")
        joke = None

    return joke


def get_new_joke(category, previous_joke=None, keyword=None, max_attempts=10):
    previous_id = previous_joke.get("id") if previous_joke else None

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
            logging.error(f"Unknown category selected in get_new_joke: '{category}'")
            return None

        if joke is None or joke.get("id") in (None, "N/A"):
            return joke

        if previous_id is None or joke.get("id") != previous_id:
            return joke

        logging.info(f"Duplicate joke ID '{previous_id}' returned, retrying for a different joke.")

    return joke


def menu_joke(current_joke,category,keyword= None):
      while True:
        if current_joke:
            clear_screen()
        joke_text = current_joke["joke"] if current_joke else "Could not retrieve a joke."
        joke_id = current_joke["id"] if current_joke else "N/A"
        if category in ("keyword-dad", "dad-jokes"):
            category_without_keyword = "Dad joke"
        elif category == "keyword-jokeapi":
            joke_category = (current_joke or {}).get("category") if current_joke else None
            category_without_keyword = joke_category.capitalize() if joke_category else "JokeAPI joke"
        else:
            category_without_keyword = category.capitalize()


        if joke_id == "N/A":
            console.print(Panel(
                "=== JOKE MENU ===\n\n"
                f"{joke_text}\n\n",
                title="JOKEVAULT"))
            input("Press Enter to return to the previous menu")
            break

        else:
            console.print(Panel(
                "=== JOKE MENU ===\n\n"
                f"{joke_text}\n\n"
                
                "What would you like to do with the joke?\n"
                f"1. Save joke in favorites as {category_without_keyword}\n"
                "2. New joke (SAME SETTINGS)\n"
                "3. Back to previous menu\n",
                title= "JOKEVAULT"))
            choice = input("Make a choice (1-3): ").strip()

            match choice:
                case "1":
                    logging.info(f"User chose to save joke ID: {joke_id}")
                    success, message = save_favorites(category= category, joke_data= current_joke)
                    if success:
                        print(message)
                    else:
                        print(message)

                    input("Press Enter to continue")
                    break
                case "2":
                    logging.info("User choice to use the same settings for a new joke.")
                    new_joke = get_new_joke(category, previous_joke=current_joke, keyword=keyword)
                    if new_joke is None:
                        print("Could not retrieve a new joke. Please try again.")
                        input("Press Enter to return to the previous menu...")
                        break
                    current_joke = new_joke
                case "3":
                    logging.info("User returned to the previous menu.")
                    break
                case _:
                    logging.warning(f"Invalid input chosen in joke_menu: '{choice}'")
                    print("Invalid choice, please select 1, 2, or 3.")
                    input("Press Enter to try again...")
                    continue


def build_list_joke(favorites, category= None):
    jokes_to_show = []
    if category:
        jokes_to_show = favorites.get(category, [])
    else:
        for category_list in favorites.values():
            jokes_to_show.extend(category_list)
    return jokes_to_show


def load_favorites():
    if not os.path.exists(FAVORITES_FILE):
        return None

    try:
        with open(FAVORITES_FILE, "r" , encoding="utf-8") as file:
            favorites = json.load(file)
    except (json.JSONDecodeError, OSError) as e:
        logging.error(f"Error reading favorites file: {e}")
        return None

    legacy_keys = [key for key in ("general", "knock-knock") if key in favorites]
    if legacy_keys:
        for key in legacy_keys:
            favorites.pop(key, None)
            logging.info(f"Removed legacy official-API favorites category '{key}'.")
        try:
            with open(FAVORITES_FILE, "w", encoding="utf-8") as file:
                json.dump(favorites, file, indent=4)
        except OSError as e:
            logging.error(f"Failed to migrate favorites file: {e}")

    return favorites


def save_favorites(category, joke_data):
    if not joke_data or joke_data.get("id") in (None, "N/A"):
        logging.warning("Attempted to save an invalid joke.")
        return False, "Cannot save an invalid joke."

    storage_category = joke_data.get("category") or category
    if storage_category in ("keyword", "keyword-dad", "keyword-jokeapi"):
        storage_category = "dad-jokes"

    favorites = load_favorites()

    if favorites is None:
        favorites = {
            "dad-jokes": [],
            "misc": [],
            "programming": [],
            "pun": [],
            "spooky": [],
            "christmas": [],
            "dark": [] ,}

    if storage_category not in favorites:
        favorites[storage_category] = []

    existing_ids = [j["id"] for j in favorites[storage_category]]
    if joke_data["id"] in existing_ids:
        logging.info(f"Joke ID '{joke_data['id']}' already saved in category '{storage_category}'.")
        return False, "This joke is already in your favorites!!"

    favorites[storage_category].append(joke_data)

    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as file:
            json.dump(favorites, file, indent=4)
        logging.info(f"joke ID '{joke_data['id']}' successfully saved to '{storage_category}'.")
        return True, "Joke saved successfully to favorites!!"

    except OSError as e:
        logging.error(f"Failed to save favorite joke: {e}")
        return False, "Could not save joke due to file error."


def display_favorites_and_manage_database(category=None):
    while True:
        clear_screen()
        favorites = load_favorites()
        if favorites is None:
            console.print(Panel("=== FAVORITES ===\n\n"
                "You haven't saved any jokes yet!\n"
                "Please save a joke first before viewing your favorites.",
                title="JOKEVAULT"))
    
            input("Press Enter to return...")
            return
    
        jokes_to_show = build_list_joke(favorites, category)
    
        if not jokes_to_show:
            category_name = category if category else "any"
            console.print(Panel(
                "=== FAVORITES ===\n\n"
                f"There are no saved jokes in the '{category_name}' category yet.",
                title="JOKEVAULT"))
    
            input("Press Enter to return...")
            return
    
        if category:
            category_name = CATEGORY_LABELS.get(category, category.upper())
            output_text = ""
            for idx, item in enumerate(jokes_to_show,1):
                output_text += f"joke #{idx} (ID: {item['id']})\n{item['joke']}\n\n"

            console.print(Panel(output_text.strip(),
            title=f"FAVORITE {category_name} JOKES"))
        else:
            counter = 1
            for cat, items in favorites.items():
                if not items:
                    continue

                output_text = ""
                for item in items:
                    output_text += f"joke #{counter} (ID: {item['id']})\n{item['joke']}\n\n"
                    counter += 1

                console.print(Panel(output_text.strip(),
                title=f"FAVORITE {CATEGORY_LABELS.get(cat, cat.upper())} JOKES"))
    
        clear_label = f"Delete ALL jokes in '{category}'" if category else "Delete ALL favorites"
        console.print(Panel(
            "What would you like to do?\n"
            "1. Delete a joke by number (#)\n"
            f"2. {clear_label}\n"
            "3. Back to previous menu\n",
            title="MANAGE FAVORITES"))
        choice = input("Enter your choice (1-3): ").strip()

        match choice:
            case "1":
                num_input = input("Enter the joke number(#) to delete: ").strip()
                if num_input.isdigit():
                    success, message = delete_favorite_by_index(index= int(num_input), category= category)
                    print(message)
                else:
                    print("Invalid input. Please enter a valid number.")
            case "2":
                confirm = input("Are you sure? This cannot be undone! (y/n): ").strip().lower()
                if confirm == "y":
                    success, message = clear_favorites(category= category)
                    print(message)
                    input("Press Enter to continue...")
                    break
                else :
                    logging.info("User cancelled clearing favorites.")
            case "3":
                logging.info("User returned from favorites management.")
                break
            case _:
                logging.warning(f"Invalid input chosen in favorites menu: '{choice}'")
                print("Invalid choice, please select 1, 2, or 3.")
                input("Press Enter to try again...\n")


def get_random_favorite_joke(category= None):
    favorites = load_favorites()
    if not favorites:
        return None, "No saved jokes found."
    jokes_list = []

    if category:
        jokes_list = favorites.get(category, [])
        category_label =category
    else:
        for category_jokes in favorites.values():
            jokes_list.extend(category_jokes)
        category_label = "all categories"

    if not jokes_list:
        return None, f"No saved jokes found in '{category_label}'."
    random_joke = random.choice(jokes_list)
    logging.info(f"Retrieved random favorite joke (ID: {random_joke.get('id')}) from '{category_label}'.")

    return random_joke, "Random favorite retrieved successfully!"


def display_random_favorite(category=None):
    clear_screen()
    joke, message = get_random_favorite_joke(category=category)

    if not joke:
        console.print(Panel(
            f"=== RANDOM FAVORITE ===\n\n{message}",
            title="JOKEVAULT"))
    else:
        title_category = category.upper() if category else "ALL FAVORITES"
        console.print(Panel(
            f"=== RANDOM FAVORITE ({title_category}) ===\n\n"
            f"ID: {joke['id']}\n\n"
            f"{joke['joke']}\n",
            title="JOKEVAULT"))

    input("Press Enter to continue...")


def delete_favorite_by_index(index, category= None):
    favorites = load_favorites()
    if not favorites:
        return False, "No favorites file found."

    jokes_to_show = build_list_joke(favorites, category)
    if index < 1 or index > len(jokes_to_show):
        return False, f"Invalid number. Choose a number between 1 and {len(jokes_to_show)}."

    target_joke = jokes_to_show[index -1]
    target_id = target_joke.get("id")

    deleted = False
    for cat, item_list in favorites.items():
        if category and cat != category:
            continue

        orig_len = len(item_list)
        favorites[cat] = [item for item in item_list if item.get("id") != target_id]
        if len(favorites[cat]) < orig_len:
            deleted = True
            break

    if not deleted:
        return False, "Could not locate joke to delete."

    try:
        with open(FAVORITES_FILE, "w", encoding= "utf-8") as f:
            json.dump(favorites, f, indent= 4)
        logging.info(f"Deleted favorite joke ID '{target_id}'.")
        return True, f"Joke #{index} (ID: {target_id}) has been removed!"

    except OSError as e:
        logging.error(f"Failed to delete favorite joke: {e}")
        return False, "Could not save changes due to a file error."


def clear_favorites(category= None):
    if not os.path.exists(FAVORITES_FILE):
        return False, "No favorites file exists."

    try:
        if category is None:
            os.remove(FAVORITES_FILE)
            logging.info("Entire favorites.json file deleted by user.")
            return True, "All favorite jokes and the storage file have been deleted!"

        else:
            favorites = load_favorites()
            if favorites and category in favorites:
                favorites[category] = []
                with open(FAVORITES_FILE, "w", encoding= "utf-8") as file:
                    json.dump(favorites, file, indent= 4)
                    logging.info(f"Cleared all jokes in category '{category}'.")
                    return True, f"All jokes in '{category}' have been deleted!"
            return False, f"No jokes found in '{category}'"

    except OSError as e:
        logging.error(f"Failed to clear favorites: {e}")
        return False, f"Error clearing favorites: {e}"

console = Console()