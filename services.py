def calculate_total_price(price: float, quantity: int) -> float:
    if price <= 0:
        raise ValueError("Price must be greater than zero")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    return round(price * quantity, 2)

def check_stock(available_stock: int, requested_quantity: int) -> bool:
    if requested_quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    return available_stock >= requested_quantity

import sqlite3
from database import DATABASE


def create_order_service(product_id: int, quantity: int):

    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            raise ValueError("Product not found")

        if not check_stock(product["stock"], quantity):
            raise ValueError("Not enough stock")

        cursor.execute(
            """
            UPDATE products
            SET stock = stock - ?
            WHERE id = ? AND stock >= ?
            """,
            (quantity, product_id, quantity)
        )

        if cursor.rowcount == 0:
            raise ValueError("Not enough stock")

        cursor.execute(
            """
            INSERT INTO orders (product_id, quantity, status)
            VALUES (?, ?, ?)
            """,
            (product_id, quantity, "pending")
        )

        order_id = cursor.lastrowid
        connection.commit()

        return {
            "id": order_id,
            "product_id": product_id,
            "product_name": product["name"],
            "quantity": quantity,
            "total_price": calculate_total_price(
                product["price"],
                quantity
            ),
            "status": "pending"
        }

    finally:
        connection.close()