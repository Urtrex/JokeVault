from rich.console import Console
from rich.panel import Panel
from datetime import datetime
from api_storage import category_dadjokes, fetch_dad_joke_by_keyword, display_favorites_and_manage_database, \
    load_favorites, menu_joke, \
    category_official_jokes, display_random_favorite, category_jokeapi_jokes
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
        greeting = time_check()
        console.print(Panel(
            "=== MAIN MENU ===\n\n"
            f"{greeting}, please choose one of the options from the menu below.\n"
            "1. Fetch a Joke by Category\n"
            "2. Search for a Joke by keyword(s) (Dad-jokes)\n"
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
        console.print(Panel(
            "=== CATEGORY MENU ===\n\n"
            "Please choose one of the category's for a joke from the menu below.\n"
            "1. Dad-jokes\n"
            "2. General jokes\n"
            "3. Pun jokes\n"
            "4. Spooky jokes\n"
            "5. Christmas jokes\n"
            "6. Programming jokes\n"
            "7. Knock-knock jokes\n"
            "8. Back to main menu\n",
            title="JOKEVAULT"))
        choice = input("Make a choice (1-8): ").strip()

        match choice:
            case "1":
                logging.info("User choice to fetch a dad-jokes.")
                joke = category_dadjokes()
                menu_joke(current_joke=joke, category="dad-jokes")
            case "2":
                logging.info("User choice to fetch a general joke.")
                joke = category_official_jokes("general")
                menu_joke(current_joke=joke, category="general")
            case "3":
                logging.info("User choice to fetch a pun joke.")
                joke = category_jokeapi_jokes("pun")
                menu_joke(current_joke=joke, category="pun")
            case "4":
                logging.info("User choice to fetch a spooky joke.")
                joke = category_jokeapi_jokes("spooky")
                menu_joke(current_joke=joke, category="spooky")
            case "5":
                logging.info("User choice to fetch a christmas joke.")
                joke = category_jokeapi_jokes("christmas")
                menu_joke(current_joke=joke, category="christmas")
            case "6":
                logging.info("User choice to fetch a programming joke.")
                joke = category_official_jokes("programming")
                menu_joke(current_joke=joke, category="programming")
            case "7":
                logging.info("User choice to fetch a knock-knock joke.")
                joke = category_official_jokes("knock-knock")
                menu_joke(current_joke=joke, category="knock-knock")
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
        console.print(Panel(
            "=== FAVORITES MENU ===\n\n"
            "Please choose one of the options from the menu below.\n"
            "1. View all favorites jokes\n"
            "2. Favorite Dad jokes\n"
            "3. Favorite General jokes\n"
            "4. Favorite Programming jokes\n"
            "5. Favorite Knock-knock jokes\n"
            "6. Favorite Pun jokes\n"
            "7. Favorite Spooky jokes\n"
            "8. Favorite Christmas jokes\n"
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
                logging.info("User choice to view general jokes.")
                display_favorites_and_manage_database("general")
            case "4":
                logging.info("User choice to view programming jokes.")
                display_favorites_and_manage_database("programming")
            case "5":
                logging.info("User choice to view knock-knock jokes.")
                display_favorites_and_manage_database("knock-knock")
            case "6":
                logging.info("User choice to view Pun jokes.")
                display_favorites_and_manage_database("pun")
            case "7":
                logging.info("User choice to view spooky jokes.")
                display_favorites_and_manage_database("spooky")
            case "8":
                logging.info("User choice to view christmas jokes.")
                display_favorites_and_manage_database("christmas")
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
        console.print(Panel(
            "=== DAD JOKES BY KEYWORD ===\n\n"
            "Enter keyword(s) to search for (e.g. 'shoe belt')\n"
            f"If you want to stop searching, type 'main'",
            title= "JOKEVAULT"))
        keyword = input("SEARCH: ").lower().strip()

        if keyword == "main":
            logging.info("User returned to the main menu.")
            break
        elif not keyword:
            print("Please enter a search term.")
            input("Press Enter to try again...\n")
            continue

        else:
            logging.info(f"User choice to search for '{keyword}'.")
            joke = fetch_dad_joke_by_keyword(keyword)
            menu_joke(current_joke= joke, category= "keyword", keyword= keyword)
            fetch_dad_joke_by_keyword(keyword)

console = Console()
main_menu()