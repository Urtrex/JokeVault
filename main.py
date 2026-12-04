from rich.console import Console
from rich.panel import Panel
from datetime import datetime
from api_storage import category_dadjokes, fetch_dad_joke_by_keyword, fetch_jokeapi_joke_by_keyword, \
    display_favorites_and_manage_database, \
    load_favorites, menu_joke, \
    display_random_favorite, category_jokeapi_jokes, clear_screen
import logging


logging.basicConfig(
    filename="app.log",
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8")

def time_check():
    hour = datetime.now().hour
    if hour < 11:
        greeting = 'Good Morning'
    elif hour < 18:
        greeting = 'Good Afternoon'
    else:
        greeting = 'Good Evening'
    return greeting


def main_menu():
    while True:
        clear_screen()
        greeting = time_check()
        console.print(Panel(
            "=== MAIN MENU ===\n\n"
            f"{greeting}, please choose one of the options from the menu below.\n"
            "1. Fetch a Joke by Category\n"
            "2. Search for a Joke by keyword(s)\n"
            "3. Manage Favorites Jokes\n"
            "4. close application\n",
            title="JOKEVAULT"))

        choice = input("Make a choice (1-4): ").strip()

        match choice:
            case "1":
                logging.info("User choice to retrieve a joke by category.")
                category_menu()
            case "2":
                logging.info("User choice to retrieve a joke by Keyword.")
                search_joke_by_keyword()
            case "3":
                logging.info("User choice to manage favorites jokes.")
                favorites_data = load_favorites()
                if favorites_data is None:
                    display_favorites_and_manage_database()
                    logging.warning("The user has not saved any jokes yet.")
                else:
                    manage_favorites_menu()
            case "4":
                logging.info("User choice to close application.")
                exit(0)
            case _:
                logging.warning(f"Invalid input chosen in main_menu: '{choice}'")
                print("Invalid choice, please select 1, 2, 3, or 4.")
                input("Press Enter to try again...")
                continue


def category_menu():
    while True:
        clear_screen()
        console.print(Panel(
            "=== CATEGORY MENU ===\n\n"
            "Please choose one of the category's for a joke from the menu below.\n"
            "1. Dad-jokes\n"
            "2. Misc jokes\n"
            "3. Programming jokes\n"
            "4. Pun jokes\n"
            "5. Spooky jokes\n"
            "6. Christmas jokes\n"
            "7. Dark jokes\n"
            "8. Back to main menu\n",
            title="JOKEVAULT"))
        choice = input("Make a choice (1-8): ").strip()

        match choice:
            case "1":
                logging.info("User choice to fetch a dad-jokes.")
                joke = category_dadjokes()
                menu_joke(current_joke=joke, category="dad-jokes")
            case "2":
                logging.info("User choice to fetch a misc joke.")
                joke = category_jokeapi_jokes("Misc")
                menu_joke(current_joke=joke, category="misc")
            case "3":
                logging.info("User choice to fetch a programming joke.")
                joke = category_jokeapi_jokes("Programming")
                menu_joke(current_joke=joke, category="programming")
            case "4":
                logging.info("User choice to fetch a pun joke.")
                joke = category_jokeapi_jokes("Pun")
                menu_joke(current_joke=joke, category="pun")
            case "5":
                logging.info("User choice to fetch a spooky joke.")
                joke = category_jokeapi_jokes("Spooky")
                menu_joke(current_joke=joke, category="spooky")
            case "6":
                logging.info("User choice to fetch a christmas joke.")
                joke = category_jokeapi_jokes("Christmas")
                menu_joke(current_joke=joke, category="christmas")
            case "7":
                logging.info("User choice to fetch a dark joke.")
                joke = category_jokeapi_jokes("Dark")
                menu_joke(current_joke=joke, category="dark")
            case "8":
                logging.info("User returned to the main menu.")
                break
            case _:
                logging.warning(f"Invalid input chosen in category_menu: '{choice}'")
                print("Invalid choice, please select 1 to 8.")
                input("Press Enter to try again...")
                continue


def manage_favorites_menu():
    while True:
        clear_screen()
        console.print(Panel(
            "=== FAVORITES MENU ===\n\n"
            "Please choose one of the options from the menu below.\n"
            "1. View all favorites jokes\n"
            "2. Favorite Dad jokes\n"
            "3. Favorite Misc jokes\n"
            "4. Favorite Programming jokes\n"
            "5. Favorite Pun jokes\n"
            "6. Favorite Spooky jokes\n"
            "7. Favorite Christmas jokes\n"
            "8. Favorite Dark jokes\n"
            "9. Random joke\n"
            "10. Back to main menu\n",
            title="JOKEVAULT"))
        choice = input("Make a choice (1-10): ").strip()

        match choice:
            case "1":
                logging.info("User choice to view all favorites jokes.")
                display_favorites_and_manage_database()
                favorites_data = load_favorites()
                if favorites_data is None:
                    break
            case "2":
                logging.info("User choice to view dad-jokes.")
                display_favorites_and_manage_database("dad-jokes")
            case "3":
                logging.info("User choice to view misc jokes.")
                display_favorites_and_manage_database("misc")
            case "4":
                logging.info("User choice to view programming jokes.")
                display_favorites_and_manage_database("programming")
            case "5":
                logging.info("User choice to view Pun jokes.")
                display_favorites_and_manage_database("pun")
            case "6":
                logging.info("User choice to view spooky jokes.")
                display_favorites_and_manage_database("spooky")
            case "7":
                logging.info("User choice to view christmas jokes.")
                display_favorites_and_manage_database("christmas")
            case "8":
                logging.info("User choice to view dark jokes.")
                display_favorites_and_manage_database("dark")
            case "9":
                logging.info("User choice to view random jokes.")
                display_random_favorite()
            case "10":
                logging.info("User returned to the main menu.")
                break
            case _:
                logging.warning(f"Invalid input chosen in favorites_menu: '{choice}'")
                print("Invalid choice, please select 1 to 10.")
                input("Press Enter to try again...")
                continue


def search_joke_by_keyword():
    while True:
        clear_screen()
        console.print(Panel(
            "=== SEARCH BY KEYWORD ===\n\n"
            "Where do you want to search?\n"
            "1. Dad-jokes\n"
            "2. JokeAPI (Misc, Programming, Pun, Spooky, Christmas)\n"
            "3. Back to main menu\n",
            title="JOKEVAULT"))
        choice = input("Make a choice (1-3): ").strip()

        if choice == "3":
            logging.info("User returned to the main menu.")
            return
        elif choice == "1":
            source_name = "Dad-jokes"
            category = "keyword-dad"
            fetch_joke = fetch_dad_joke_by_keyword
        elif choice == "2":
            source_name = "JokeAPI"
            category = "keyword-jokeapi"
            fetch_joke = fetch_jokeapi_joke_by_keyword
        else:
            logging.warning(f"Invalid input chosen in search_joke_by_keyword: '{choice}'")
            print("Invalid choice, please select 1, 2, or 3.")
            input("Press Enter to try again...")
            continue

        while True:
            clear_screen()
            console.print(Panel(
                f"=== {source_name.upper()} BY KEYWORD ===\n\n"
                "Enter keyword(s) to search for (e.g. 'shoe belt')\n"
                "Type 'back' to change search source or 'main' to return to the main menu.",
                title="JOKEVAULT"))
            keyword = input("SEARCH: ").lower().strip()

            if keyword == "main":
                logging.info("User returned to the main menu.")
                return
            elif keyword == "back":
                break
            elif not keyword:
                print("Please enter a search term.")
                input("Press Enter to try again...\n")
                continue

            logging.info(f"User choice to search '{source_name}' for '{keyword}'.")
            joke = fetch_joke(keyword)
            menu_joke(current_joke=joke, category=category, keyword=keyword)

console = Console()
main_menu()