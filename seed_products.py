import sqlite3

from database import DATABASE, create_database
from main import products


def seed_products():
    create_database()

    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]

        if count > 0:
            print("Database already contains products.")
            return

        initial_products = products + [
            {
                "id": 7,
                "name": "Rose Water Toner",
                "price": 14.99,
                "stock": 20
            }
        ]

        for product in initial_products:
            cursor.execute(
                """
                INSERT INTO products (id, name, price, stock)
                VALUES (?, ?, ?, ?)
                """,
                (
                    product["id"],
                    product["name"],
                    product["price"],
                    product["stock"]
                )
            )

        connection.commit()

        print("7 products saved successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_products()