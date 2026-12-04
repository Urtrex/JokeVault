from rich.console import Console
from rich.panel import Panel
import requests
import random
import logging
import json
import os

FAVORITES_FILE = "favorites.json"


def category_dadjokes():
    dad_url = "https://icanhazdadjoke.com/"
    headers = {"Accept": "application/json"}

    try:
        response_dad = requests.get(dad_url, headers=headers, timeout=5)

        if response_dad.status_code == 200:
            data = response_dad.json()
            joke = {"id":data.get("id"),"joke":data.get("joke")}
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


def category_official_jokes(category):
    official_url = f"https://official-joke-api.appspot.com/jokes/{category}/random"

    try:
        response_official = requests.get(official_url,timeout= 5)

        if response_official.status_code == 200:
            data = response_official.json()

            if isinstance(data,list) and len(data) > 0:
                data = data[0]

            full_joke = f"{data.get('setup')}\n\n{data.get('punchline')}"

            joke = {"id":str(data.get("id")),
                    "joke": full_joke}
            logging.info(f"Official joke successfully retrieved for category: '{category}'")

        else:
            logging.error(f"HTTP-error with the official joke API. Statuscode: {response_official.status_code}")
            if response_official.status_code == 503:
                joke = {"id": "N/A", "joke":(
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

                joke = {"id": str(data.get("id")),"joke": full_joke}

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
                joke = {"id":select_joke.get("id"),"joke":select_joke.get("joke")}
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


def menu_joke(current_joke,category,keyword= None):
      while True:
        joke_text = current_joke["joke"] if current_joke else "Could not retrieve a joke."
        joke_id = current_joke["id"] if current_joke else "N/A"
        if category in ("keyword", "dad-jokes"):
            category_without_keyword  = "Dad joke"
        else:
            category_without_keyword = category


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
                    match category:
                        case "general" | "programming" | "knock-knock":
                            current_joke = category_official_jokes(category)
                        case "pun" | "spooky" | "christmas":
                            current_joke = category_jokeapi_jokes(category)
                        case "dad-jokes":
                            current_joke = category_dadjokes()
                        case "keyword":
                            current_joke = fetch_dad_joke_by_keyword(keyword)
                        case _:
                            logging.error(f"Unknown category selected in menu_joke: '{category}'")
                            print("Unknown category error.")
                            input("Press Enter to return to the previous menu...")
                            break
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
            return json.load(file)
    except (json.JSONDecodeError, OSError) as e:
        logging.error(f"Error reading favorites file: {e}")
        return None


def save_favorites(category, joke_data):
    if category == "keyword":
        category = "dad-jokes"
    if not joke_data or joke_data.get("id") == "N/A":
        logging.warning("Attempted to save an invalid joke.")
        return False, "Cannot save an invalid joke."

    favorites = load_favorites()

    if favorites is None:
        favorites = {
            "dad-jokes": [],
            "general": [],
            "programming": [],
            "knock-knock": [],
            "pun": [],
            "spooky": [],
            "christmas": [] ,}

    if category not in favorites:
        favorites[category] = []

    existing_ids = [j["id"] for j in favorites[category]]
    if joke_data["id"] in existing_ids:
        logging.info(f"Joke ID '{joke_data['id']}' already saved in category '{category}'.")
        return False, "This joke is already in your favorites!!"

    favorites[category].append(joke_data)

    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as file:
            json.dump(favorites, file, indent=4)
        logging.info(f"joke ID '{joke_data['id']}' successfully saved to '{category}'.")
        return True, "Joke saved successfully to favorites!!"

    except OSError as e:
        logging.error(f"Failed to save favorite joke: {e}")
        return False, "Could not save joke due to file error."


def display_favorites_and_manage_database(category=None):
    while True:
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
    
        category_name = category.upper() if category else "".strip()
        output_text = ""
        for idx, item in enumerate(jokes_to_show,1):
            output_text += f"joke #{idx} (ID: {item['id']})\n{item['joke']}\n\n"
    
        console.print(Panel(output_text.strip(),
        title=f"FAVORITE {category_name} JOKES"))
    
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