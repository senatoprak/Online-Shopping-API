# Sena's Beauty & Care Store

## Project Description

This project is a cloud-ready e-commerce REST API developed using Python, FastAPI, and SQLite.

The application manages beauty and skincare products, customer orders, user registration, and JWT authentication.

A static HTML website is hosted on Amazon S3 to present the project and its API endpoints.

## Technologies Used

- Python
- FastAPI
- SQLite
- Pydantic
- JWT Authentication
- Swagger / OpenAPI
- Python unittest
- AWS S3

## Project Structure

- main.py - API endpoints and authentication
- database.py - SQLite database initialization
- services.py - Business logic
- seed_products.py - Initial product data
- test_services.py - Unit tests
- index.html - Static website
- requirements.txt - Python dependencies

## Installation

1. Clone or download the repository.
2. Open the project folder.
3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Create a `.env` file containing:

```env
JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ALGORITHM=HS256
```

7. Initialize the database:

```bash
python database.py
```

8. Add initial products:

```bash
python seed_products.py
```

9. Run the API:

```bash
uvicorn main:app --reload
```

10. Open Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /products | List all products |
| POST | /products | Create a product |
| GET | /products/{product_id} | Get a product |
| PUT | /products/{product_id} | Update a product |
| DELETE | /products/{product_id} | Delete a product |
| GET | /orders | List orders |
| POST | /orders | Create an order |
| POST | /register | Register a user |
| POST | /login | Login and receive JWT |
| GET | /protected | Access protected resource |

## Example Requests

### Create Product

```json
{
  "name": "Facial Cleanser",
  "price": 18.99,
  "stock": 30
}
```

### Create Order

```json
{
  "product_id": 1,
  "quantity": 2
}
```

### Register User

```json
{
  "username": "example_user",
  "password": "Example123!"
}
```

## Authentication

The API uses JWT authentication.

Users can register through `/register` and log in through `/login`.

After successful login, an access token is returned.

The token must be included in the Authorization header to access `/protected`.

## Error Handling

The API handles common HTTP errors:

- 400 - Bad Request
- 401 - Unauthorized
- 404 - Not Found
- 422 - Validation Error
- 500 - Internal Server Error

## Unit Tests

The project contains five unit tests for business logic.

Run tests using:

```bash
python -m unittest test_services -v
```

## AWS S3 Website

The project website is hosted on Amazon S3.

Website URL:

http://senas-beauty-care-store.s3-website.eu-north-1.amazonaws.com

## Project Status

- CRUD operations tested successfully
- Orders tested successfully
- User registration and login tested
- JWT authentication tested
- Five unit tests passed
- AWS S3 static website deployed