# Contacts API

REST API for managing contacts built with **FastAPI** and **SQLAlchemy** (PostgreSQL).  
Supports JWT authentication, email verification, rate limiting, CORS, and Cloudinary avatar upload.

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- [PostgreSQL](https://www.postgresql.org/) — database
- [Pydantic](https://docs.pydantic.dev/) — data validation
- [Uvicorn](https://www.uvicorn.org/) — ASGI server
- [python-jose](https://python-jose.readthedocs.io/) — JWT tokens
- [passlib / bcrypt](https://passlib.readthedocs.io/) — password hashing
- [fastapi-mail](https://sabuhish.github.io/fastapi-mail/) — email verification
- [slowapi](https://slowapi.readthedocs.io/) — rate limiting
- [cloudinary](https://cloudinary.com/documentation) — avatar storage

## Requirements

- Python 3.10+
- PostgreSQL running locally
- Cloudinary account (for avatar upload)
- SMTP credentials (for email verification)

## Setup

**1. Clone the repository and navigate to the project folder:**

```bash
git clone <repo-url>
cd UMT-pythonweb-hw-11
```

**2. Create and activate a virtual environment:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies:**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables:**

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/<db_name>

SECRET_KEY=your_long_random_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EMAIL_TOKEN_EXPIRE_HOURS=24

MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_email_app_password
MAIL_FROM=your_email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

**5. Run the server:**

```bash
uvicorn main:app --reload
```

The database tables are created automatically on first startup.

## API Endpoints

Base URL: `http://127.0.0.1:8000`

### Auth

| Method | Endpoint | Description | Status codes |
|--------|----------|-------------|--------------|
| `POST` | `/auth/register` | Register a new user | `201` Created, `409` Conflict |
| `POST` | `/auth/login` | Login and get JWT token | `200` OK, `401` Unauthorized |
| `GET`  | `/auth/verify/{token}` | Verify email address | `200` OK, `400` Bad Request |

### Users

> All endpoints require `Authorization: Bearer <token>` header.

| Method | Endpoint | Description | Status codes |
|--------|----------|-------------|--------------|
| `GET`    | `/users/me`        | Get current user profile (10 req/min) | `200` OK, `401` Unauthorized |
| `PATCH`  | `/users/me/avatar` | Upload avatar via Cloudinary           | `200` OK, `401` Unauthorized |

### Contacts

> All endpoints require `Authorization: Bearer <token>` header.  
> Each user has access only to their own contacts.

| Method   | Endpoint                  | Description                           | Status codes |
|----------|---------------------------|---------------------------------------|--------------|
| `POST`   | `/contacts/`              | Create a new contact                  | `201` Created, `401` Unauthorized, `409` Conflict |
| `GET`    | `/contacts/`              | Get all contacts (supports search)    | `200` OK, `401` Unauthorized |
| `GET`    | `/contacts/birthdays`     | Contacts with birthdays in 7 days     | `200` OK, `401` Unauthorized |
| `GET`    | `/contacts/{id}`          | Get a contact by ID                   | `200` OK, `401` Unauthorized, `404` Not Found |
| `PUT`    | `/contacts/{id}`          | Update a contact                      | `200` OK, `401` Unauthorized, `404` Not Found, `409` Conflict |
| `DELETE` | `/contacts/{id}`          | Delete a contact                      | `204` No Content, `401` Unauthorized, `404` Not Found |

### Search (Query Parameters)

`GET /contacts/?first_name=John&last_name=Doe&email=example`

All parameters are optional and can be combined (case-insensitive search).

## Contact Fields

| Field             | Type   | Required | Description           |
|-------------------|--------|----------|-----------------------|
| `first_name`      | string | yes      | First name            |
| `last_name`       | string | yes      | Last name             |
| `email`           | string | yes      | Email address         |
| `phone`           | string | yes      | Phone number          |
| `birthday`        | date   | yes      | Birthday (YYYY-MM-DD) |
| `additional_info` | string | no       | Additional notes      |

## Interactive Documentation

| Tool    | URL |
|---------|-----|
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc      | `http://127.0.0.1:8000/redoc` |
