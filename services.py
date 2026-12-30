import sqlite3
from database import DATABASE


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

        total_price = calculate_total_price(
            product["price"],
            quantity
        )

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
            "total_price": total_price,
            "status": "pending"
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def create_product_service(name: str, price: float, stock: int):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO products (name, price, stock)
            VALUES (?, ?, ?)
            """,
            (name, price, stock)
        )

        new_id = cursor.lastrowid
        connection.commit()

        return {
            "id": new_id,
            "name": name,
            "price": price,
            "stock": stock
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_products_service():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, name, price, stock FROM products ORDER BY id"
        )

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_product_service(product_id: int):
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, name, price, stock FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            return None

        return dict(product)

    finally:
        connection.close()


def update_product_service(product_id: int, name: str, price: float, stock: int):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE products
            SET name = ?, price = ?, stock = ?
            WHERE id = ?
            """,
            (name, price, stock, product_id)
        )

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return {
            "id": product_id,
            "name": name,
            "price": price,
            "stock": stock
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_product_service(product_id: int):
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return {
            "message": "Product deleted successfully",
            "deleted_id": product_id
        }

    except sqlite3.IntegrityError:
        connection.rollback()
        raise ValueError(
            "Product cannot be deleted because it has orders"
        )

    finally:
        connection.close()