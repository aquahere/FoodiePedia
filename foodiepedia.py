import webbrowser
from urllib.parse import urlencode

import sql_functions


CUISINES = {
    "1": {
        "name": "Vegetarian",
        "table": "veg",
    },
    "2": {
        "name": "Non-vegetarian",
        "table": "nonveg",
    },
    "3": {
        "name": "Seafood",
        "table": "seafood",
    },
    "4": {
        "name": "Desserts",
        "table": "desserts",
    },
}


def show_section(title, lines):
    print("\n" + "=" * 40)
    print(title)
    for line in lines:
        print(line)
    print("=" * 40)


def read_multiline(prompt):
    print(prompt + " (enter a single '.' on a line to finish)")
    lines = []
    while True:
        line = input()
        if line == ".":
            return "\n".join(lines)
        lines.append(line)


def get_dishes(cuisine):
    return sql_functions.get_dishes(cuisine["table"])


def match_dish(dishes, name):
    for dish in dishes:
        if dish.lower() == name.lower():
            return dish
    return None


def choose_dish(cuisine):
    dishes = get_dishes(cuisine)
    if not dishes:
        print("No dishes found in this category.")
        return None

    show_section("DISHES", dishes)
    return match_dish(dishes, input("\nEnter a dish name: ").strip())


def find_recipe(cuisine):
    dish = input("Enter a dish name: ").strip()
    if not dish:
        print("Please enter a dish name.")
        return

    matching_dish = match_dish(get_dishes(cuisine), dish)
    if matching_dish is None:
        search_url = "https://www.google.com/search?" + urlencode(
            {"q": dish + " recipe"}
        )
        print("Dish not found locally. Searching online...")
        if not webbrowser.open(search_url):
            print("Couldn't open a browser. Search online: " + search_url)
        return

    ingredients, recipe = sql_functions.get_recipe(cuisine["table"], matching_dish)
    show_section(
        matching_dish,
        [
            "INGREDIENTS",
            ingredients or "(No ingredients listed)",
            "",
            "RECIPE",
            recipe or "(No recipe listed)",
        ],
    )


def add_recipe(cuisine):
    dish = input("New dish name: ").strip()
    if not dish:
        print("Dish name cannot be empty.")
        return

    if match_dish(get_dishes(cuisine), dish) is not None:
        print("That dish is already in this category.")
        return

    ingredients = read_multiline("Enter ingredients")
    recipe = read_multiline("Enter recipe")
    sql_functions.add(cuisine["table"], dish, ingredients, recipe)
    print("Recipe added.")


def edit_recipe(cuisine):
    dish = choose_dish(cuisine)
    if dish is None:
        return

    show_section(
        "EDIT RECIPE",
        ["1. Dish name", "2. Ingredients", "3. Recipe"],
    )
    choice = input("Choose an item to edit: ").strip()
    if choice not in {"1", "2", "3"}:
        print("Invalid choice.")
        return

    if choice == "1":
        value = input("Enter the new dish name: ").strip()
        if not value:
            print("Dish name cannot be empty.")
            return
    else:
        field = "ingredients" if choice == "2" else "recipe"
        value = read_multiline("Enter the new " + field)

    sql_functions.edit(int(choice) - 1, cuisine["table"], dish, value)
    print("Recipe updated.")


def delete_recipe(cuisine):
    dish = choose_dish(cuisine)
    if dish is None:
        return

    if input(f"Delete '{dish}'? [y/N]: ").strip().lower() == "y":
        sql_functions.delete(cuisine["table"], dish)
        print("Recipe deleted.")
    else:
        print("Deletion cancelled.")


def cuisine_menu(cuisine):
    while True:
        show_section(
            cuisine["name"].upper() + " RECIPES",
            [
                "1. List dishes",
                "2. Search for a dish",
                "3. Add a recipe",
                "4. Edit a recipe",
                "5. Delete a recipe",
                "0. Back",
            ],
        )
        choice = input("Choose an option: ").strip()

        if choice == "0":
            return
        if choice == "1":
            dishes = get_dishes(cuisine)
            show_section("DISHES", dishes or ["No dishes found."])
        elif choice == "2":
            find_recipe(cuisine)
        elif choice == "3":
            add_recipe(cuisine)
        elif choice == "4":
            edit_recipe(cuisine)
        elif choice == "5":
            delete_recipe(cuisine)
        else:
            print("Invalid choice. Please choose 0-5.")


def foodiepedia():
    while True:
        options = []
        for number, cuisine in CUISINES.items():
            options.append(f"{number}. {cuisine['name']}")
        options.append("0. Exit")
        show_section("FOODIEPEDIA", options)
        choice = input("Choose a category: ").strip()

        if choice == "0":
            print("Goodbye!")
            return
        cuisine = CUISINES.get(choice)
        if cuisine is None:
            print("Invalid choice. Please choose 0-4.")
        else:
            cuisine_menu(cuisine)


if __name__ == "__main__":
    try:
        foodiepedia()
    except EOFError:
        print("\nGoodbye!")
