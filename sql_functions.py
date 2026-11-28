import os
import mysql.connector

connection = mysql.connector.connect(
    host=os.environ.get("FOODIEPEDIA_DB_HOST", "localhost"),
    user=os.environ.get("FOODIEPEDIA_DB_USER", "root"),
    password=os.environ.get("FOODIEPEDIA_DB_PASSWORD", "12345"),
    database="foodiepedia",
)
cursor = connection.cursor()

TABLES = {"veg", "nonveg", "seafood", "desserts"}
FIELDS = ["dish", "ingredients", "recipe"]


def _check_table(table):
    if table not in TABLES:
        raise ValueError("Unknown recipe category: " + table)


def get_dishes(table):
    _check_table(table)
    cursor.execute("SELECT dish FROM " + table)
    dishes = []
    for row in cursor.fetchall():
        dishes.append(row[0])
    return dishes


def get_recipe(table, dish):
    _check_table(table)
    cursor.execute(
        "SELECT ingredients, recipe FROM " + table + " WHERE dish = %s",
        (dish,),
    )
    row = cursor.fetchone()
    if row is None:
        return "", ""
    return row[0], row[1]


def add(table, dish, ingredients, recipe):
    _check_table(table)
    cursor.execute(
        "INSERT INTO " + table + " VALUES (%s, %s, %s)",
        (dish, ingredients, recipe),
    )
    connection.commit()


def edit(field_number, table, dish, new_value):
    _check_table(table)
    if field_number not in (0, 1, 2):
        raise ValueError("Unknown recipe field.")

    field = FIELDS[field_number]
    cursor.execute(
        "UPDATE " + table + " SET " + field + " = %s WHERE dish = %s",
        (new_value, dish),
    )
    connection.commit()


def delete(table, dish):
    _check_table(table)
    cursor.execute("DELETE FROM " + table + " WHERE dish = %s", (dish,))
    connection.commit()