from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
import sqlite3
from database import DATABASE
from pwdlib import PasswordHash
import os
import jwt
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services import create_order_service
from fastapi import Request
from fastapi.responses import JSONResponse
import logging

app = FastAPI(
    title="Online Shopping API",
    description="Cloud-based E-commerce REST API",
    version="1.0.0"
)

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unexpected application error")

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error"
        }
    )

load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

def create_access_token(username: str):
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)

    payload = {
        "sub": username,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        username = payload.get("sub")

        if not username:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing")

password_hash = PasswordHash.recommended()

@app.get("/")
def home():
    return {
        "message": "Welcome to Sena's Online Shopping API",
        "status": "success"
    }



class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Facial Cleanser",
                "price": 18.99,
                "stock": 30
            }
        }
    )


class OrderCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "product_id": 1,
                "quantity": 2
            }
        }
    )



class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    username: str
    password: str

products = [
    {"id": 1, "name": "Facial Cleanser", "price": 18.99, "stock": 30},
    {"id": 2, "name": "Moisturizing Cream", "price": 24.99, "stock": 25},
    {"id": 3, "name": "Vitamin C Serum", "price": 32.50, "stock": 20},
    {"id": 4, "name": "Sunscreen SPF 50", "price": 21.99, "stock": 35},
    {"id": 5, "name": "Hair Repair Mask", "price": 19.50, "stock": 15},
    {"id": 6, "name": "Body Lotion", "price": 16.99, "stock": 40}
]


@app.get(
    "/products",
    summary="Get All Products",
    description="Returns a list of all products stored in the SQLite database."
)
def get_products():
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


@app.post(
    "/products",
    status_code=201,
    summary="Create Product",
    description="Creates a new product with a name, price, and stock quantity."
)
def create_product(product: ProductCreate):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO products (name, price, stock)
            VALUES (?, ?, ?)
            """,
            (product.name, product.price, product.stock)
        )

        new_id = cursor.lastrowid
        connection.commit()

        return {
            "id": new_id,
            "name": product.name,
            "price": product.price,
            "stock": product.stock
        }

    finally:
        connection.close()


@app.get(
    "/products/{product_id}",
    summary="Get Product by ID",
    description="Returns the details of a specific product using its ID."
)
def get_product(product_id: int):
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
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return dict(product)

    finally:
        connection.close()


@app.put(
    "/products/{product_id}",
    summary="Update Product",
    description="Updates the name, price, and stock quantity of an existing product."
)
def update_product(product_id: int, product: ProductCreate):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE products
            SET name = ?, price = ?, stock = ?
            WHERE id = ?
            """,
            (
                product.name,
                product.price,
                product.stock,
                product_id
            )
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        connection.commit()

        return {
            "id": product_id,
            "name": product.name,
            "price": product.price,
            "stock": product.stock
        }

    finally:
        connection.close()


@app.delete(
    "/products/{product_id}",
    summary="Delete Product",
    description="Deletes a product by its ID if it has no associated orders."
)
def delete_product(product_id: int):
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        connection.commit()

        return {
            "message": "Product deleted successfully",
            "deleted_id": product_id
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Product cannot be deleted because it has orders"
        )

    finally:
        connection.close()

@app.post(
    "/orders",
    status_code=201,
    summary="Create Order",
    description="Creates a new order, checks product stock, and calculates the total price."
)
def create_order(order: OrderCreate):
    try:
        return create_order_service(
            order.product_id,
            order.quantity
        )

    except ValueError as error:
        if str(error) == "Product not found":
            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.get(
    "/orders",
    summary="Get All Orders",
    description="Returns all customer orders with product details and order status."
)
def get_orders():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                orders.id,
                orders.product_id,
                products.name AS product_name,
                orders.quantity,
                orders.status
            FROM orders
            JOIN products
                ON orders.product_id = products.id
            ORDER BY orders.id
        """)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    finally:
        connection.close()

@app.post(
    "/register",
    status_code=201,
    summary="Register User",
    description="Registers a new user with a unique username and securely hashed password."
)
def register_user(user: UserRegister):

    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (user.username,)
        )

        existing_user = cursor.fetchone()

        if existing_user is not None:
            raise HTTPException(
                status_code=400,
                detail="Username already exists"
            )

        hashed_password = password_hash.hash(user.password)

        cursor.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            """,
            (user.username, hashed_password)
        )

        user_id = cursor.lastrowid
        connection.commit()

        return {
            "id": user_id,
            "username": user.username,
            "message": "User registered successfully"
        }

    finally:
        connection.close()

@app.post(
    "/login",
    summary="User Login",
    description="Authenticates a registered user and returns a JWT access token."
)
def login_user(user: UserLogin):

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (user.username,)
        )

        existing_user = cursor.fetchone()

        if existing_user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        if not password_hash.verify(
            user.password,
            existing_user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

       

        access_token = create_access_token(
            existing_user["username"]
        ) 
            
        return {
            "message": "Login successful",
            "username": existing_user["username"],
            "access_token": access_token,
            "token_type": "bearer"
        }

    finally:
        connection.close()

@app.get(
    "/protected",
    summary="Protected Endpoint",
    description="Returns protected information only to users with a valid JWT access token."
)
def protected_route(username: str = Depends(get_current_user)):
    return {
        "message": "You have access to this protected endpoint",
        "username": username
    }

