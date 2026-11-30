# Foodiepedia®

Foodiepedia® is a simple recipe program. It can list, search, add, edit, and
delete recipes stored in a MySQL database. If a searched dish is not in the
database, the program opens an online recipe search in your web browser.

## What you need

- Python
- MySQL Server
- The MySQL connector for Python

Install the connector with:

```text
python -m pip install mysql-connector-python
```

## Set up the database

1. Start MySQL Server.
2. If your MySQL settings are different from the program's defaults, set
   `FOODIEPEDIA_DB_HOST`, `FOODIEPEDIA_DB_USER`, and
   `FOODIEPEDIA_DB_PASSWORD` in your environment.
3. Open a terminal in the Foodiepedia folder and run:

   ```text
   python foodiepedia_database.py
   ```

   This creates the database and loads the recipes from `Recipe.txt`. You can
   run it again without adding the same dishes a second time.

## Run Foodiepedia

Run this from the Foodiepedia folder:

```text
python foodiepedia.py
```

Choose a cuisine and then choose what you want to do. When you enter
ingredients or a recipe, type a single period (`.`) on a line by itself to
finish.
