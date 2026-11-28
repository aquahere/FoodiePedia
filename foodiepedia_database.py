import os

import mysql.connector as con


DISHES = {
    "nonveg": [
        "Tandoori Chicken", "Chicken Tikka", "Chicken Lababdar",
        "Afghani Chicken", "Chicken Biriyani", "Mutton", "Chicken Dumplings",
        "Chilli Chicken", "Chicken Wings", "Ramen", "Chicken Hakka Noodles",
        "Lasagna", "Grilled Chicken and Mozzarella Panini",
    ],
    "veg": [
        "Veg Pizza", "Shahi Paneer", "Matar Paneer", "Gobhi Aloo", "Samosa",
        "Spring Roll", "Dahi Kebab", "Rajma", "Dal Makhani", "Veg Sandwich",
    ],
    "seafood": [
        "Goan Fish", "Fish Orley", "Beer Battered Fish", "Tempura Sushi", "Crab",
    ],
    "desserts": ["Ice Cream Sundae", "Waffle", "Kheer", "Cold Coffee"],
}

TABLES = {
    "veg": "CREATE TABLE IF NOT EXISTS veg (dish VARCHAR(100), ingredients VARCHAR(7000), recipe VARCHAR(9000))",
    "nonveg": "CREATE TABLE IF NOT EXISTS nonveg (dish VARCHAR(100), ingredients VARCHAR(7000), recipe VARCHAR(9000))",
    "seafood": "CREATE TABLE IF NOT EXISTS seafood (dish VARCHAR(100), ingredients VARCHAR(7000), recipe VARCHAR(9000))",
    "desserts": "CREATE TABLE IF NOT EXISTS desserts (dish VARCHAR(100), ingredients VARCHAR(7000), recipe VARCHAR(9000))",
}


def _read_recipes():
    with open("Recipe.txt", "r", encoding="utf-8") as recipe_file:
        contents = recipe_file.read()

    sections = contents.split("$$$")
    if len(sections) != len(DISHES):
        raise ValueError(
            f"Recipe.txt should contain {len(DISHES)} sections separated by '$$$'; "
            f"found {len(sections)}."
        )

    recipes = {}
    for (table, dishes), section in zip(DISHES.items(), sections):
        entries = section.split("@@@")
        if len(entries) != len(dishes):
            raise ValueError(
                f"Recipe.txt section for {table} should contain {len(dishes)} "
                f"recipes; found {len(entries)}."
            )

        rows = []
        for dish, entry in zip(dishes, entries):
            fields = entry.split("###")
            if len(fields) != 2:
                raise ValueError(
                    f"Recipe for {dish!r} in Recipe.txt must have ingredients "
                    "and recipe separated by '###'."
                )
            rows.append((dish, fields[0], fields[1]))
        recipes[table] = rows

    return recipes


def create_database(password=None):
    recipes = _read_recipes()
    connection = con.connect(
        host=os.environ.get("FOODIEPEDIA_DB_HOST", "localhost"),
        user=os.environ.get("FOODIEPEDIA_DB_USER", "root"),
        password=password if password is not None else os.environ.get(
            "FOODIEPEDIA_DB_PASSWORD", "12345"
        ),
    )
    cursor = connection.cursor()

    try:
        cursor.execute("CREATE DATABASE IF NOT EXISTS foodiepedia")
        cursor.execute("USE foodiepedia")

        for statement in TABLES.values():
            cursor.execute(statement)

        for table, rows in recipes.items():
            insert = (
                f"INSERT INTO {table} (dish, ingredients, recipe) "
                "SELECT %s, %s, %s FROM DUAL "
                f"WHERE NOT EXISTS (SELECT 1 FROM {table} WHERE dish = %s)"
            )
            for dish, ingredients, recipe in rows:
                cursor.execute(insert, (dish, ingredients, recipe, dish))

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_database()
