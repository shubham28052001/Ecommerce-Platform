# E-Commerce Backend

A RESTful backend for an e-commerce application built with Flask, PostgreSQL, SQLAlchemy, Flask-Migrate, JWT extensions, and Bcrypt password hashing.

> Current implementation: application setup, PostgreSQL integration, database migrations, health endpoints, and user registration are available. Login, JWT issuance, protected routes, products, categories, carts, and orders are not implemented yet.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Database Setup](#database-setup)
- [Database Migrations](#database-migrations)
- [Running the Application](#running-the-application)
- [API Reference](#api-reference)
- [User Model](#user-model)
- [Testing](#testing)
- [Development Notes](#development-notes)
- [Troubleshooting](#troubleshooting)
- [Project Status](#project-status)
- [Security](#security)

## Features

- Flask application factory
- PostgreSQL database integration through SQLAlchemy
- Bcrypt password hashing
- Duplicate-email validation during registration
- Database migration support through Flask-Migrate/Alembic
- API and database health checks
- JWT extension initialization
- REST-style JSON responses

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application runtime |
| Flask 3.1.3 | Web framework |
| Flask-SQLAlchemy 3.1.1 | ORM and database integration |
| SQLAlchemy 2.1.9 | Database toolkit |
| Flask-Migrate 4.1.0 / Alembic 1.20.1 | Database migrations |
| PostgreSQL | Relational database |
| Psycopg 3.3.9 | PostgreSQL database driver |
| Flask-JWT-Extended 4.7.4 | JWT support |
| Flask-Bcrypt 1.0.1 | Password hashing |
| python-dotenv 1.2.4 | Environment variable loading |

The complete pinned dependency list is available in [requirements.txt](requirements.txt).

## Project Structure

```text
Backend/
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py
│   ├── routes/
│   │   ├── auth.py
│   │   └── health.py
│   ├── services/
│   │   └── auth_service.py
│   ├── __init__.py
│   └── extensions.py
├── migrations/
│   ├── versions/
│   │   └── 9f6fe6797dec_create_users_table.py
│   ├── alembic.ini
│   ├── env.py
│   ├── README
│   └── script.py.mako
├── myenv/
├── .env
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

### Main Components

- `run.py` creates the Flask application and starts the development server.
- `config.py` loads configuration values from environment variables.
- `app/__init__.py` contains the application factory and registers route blueprints.
- `app/extensions.py` creates shared extension instances.
- `app/models/` contains SQLAlchemy models.
- `app/routes/` contains HTTP route handlers.
- `app/services/` contains business logic.
- `migrations/` contains Alembic database migrations.

## Prerequisites

Install the following:

- Windows 10 or 11
- Python 3.11
- PostgreSQL
- `pip`
- Optional: PostgreSQL pgAdmin

## Installation

Open PowerShell in the `Backend` directory.

```powershell
cd "C:\Users\shubh\OneDrive\Desktop\Ecommerce\Backend"
```

Create a virtual environment:

```powershell
py -3.11 -m venv myenv
```

Activate it:

```powershell
.\myenv\Scripts\Activate.ps1
```

Upgrade `pip` and install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

To deactivate the virtual environment later:

```powershell
deactivate
```

## Environment Configuration

Create a `.env` file in the `Backend` directory:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
Database_URI=postgresql+psycopg://postgres:your_password@localhost:5432/ECommerce
```

The configuration names are case-sensitive and are read by [config.py](config.py):

| Variable | Required | Purpose |
|---|---|---|
| `SECRET_KEY` | Yes | Flask and JWT secret configuration |
| `Database_URI` | Yes | SQLAlchemy PostgreSQL connection URI |

Example PostgreSQL URI:

```text
postgresql+psycopg://<username>:<password>@<host>:<port>/<database>
```

Do not commit `.env`, real passwords, secret keys, or production database credentials.

## Database Setup

Create the PostgreSQL database. From `psql`:

```sql
CREATE DATABASE "ECommerce";
```

Or create a database named `ECommerce` with pgAdmin.

Make sure PostgreSQL is running and that the username and password in `Database_URI` are valid.

## Database Migrations

The repository already contains an initial migration that creates the `users` table.

Apply it:

```powershell
flask --app run db upgrade
```

Common migration commands:

```powershell
# Check migration state
flask --app run db current

# View migration history
flask --app run db history

# Generate a migration after model changes
flask --app run db migrate -m "Describe the change"

# Apply pending migrations
flask --app run db upgrade

# Undo the latest migration
flask --app run db downgrade
```

The initial migration ID is `9f6fe6797dec_create_users_table`.

## Running the Application

Start the Flask development server:

```powershell
python run.py
```

The server runs at:

```text
http://127.0.0.1:5000
```

Debug mode is enabled by `run.py`. Do not use the development server in production.

Alternatively, run it through the Flask CLI:

```powershell
flask --app run run
```

## API Reference

All endpoints return JSON.

### Health Check

```http
GET /api/health
```

Response: `200 OK`

```json
{
  "success": true,
  "message": "API is healthy"
}
```

### Database Health Check

```http
GET /api/db-health
```

Success response: `200 OK`

```json
{
  "success": true,
  "message": "Database connection is healthy"
}
```

Database failure response: `500 Internal Server Error`

```json
{
  "success": false,
  "message": "Database connection failed: <database error>"
}
```

### Register User

```http
POST /api/auth/register
Content-Type: application/json
```

Request body:

```json
{
  "full_name": "Shubham",
  "email": "shubham@example.com",
  "password": "Test@12345"
}
```

Success response: `201 Created`

```json
{
  "success": true,
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "full_name": "Shubham",
    "email": "shubham@example.com",
    "role": "customer",
    "is_active": true,
    "created_at": "2026-12-04T23:01:39.295890+00:00"
  }
}
```

Missing JSON/body or missing required fields: `400 Bad Request`

```json
{
  "success": false,
  "message": "All fields are required"
}
```

No JSON body returns:

```json
{
  "success": false,
  "message": "No input data provided"
}
```

Duplicate email: `400 Bad Request`

```json
{
  "success": false,
  "message": "Email already exists"
}
```

### Endpoint Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Confirm that the Flask API is running |
| `GET` | `/api/db-health` | Confirm that PostgreSQL is reachable |
| `POST` | `/api/auth/register` | Create a customer account |

## User Model

The `User` model maps to the `users` PostgreSQL table.

| Column | Type | Constraints | Default |
|---|---|---|---|
| `id` | Integer | Primary key | Generated by PostgreSQL/SQLAlchemy |
| `full_name` | String(100) | Not null | None |
| `email` | String(100) | Unique index, not null | None |
| `password_hash` | String(200) | Not null | None |
| `role` | String(50) | Not null | `customer` |
| `is_active` | Boolean | Not null | `true` |
| `created_at` | DateTime with timezone | Not null | Current UTC datetime |

Passwords are never returned or stored as plain text. The registration service hashes them with Bcrypt before adding the user to the session.

## Testing

Postman, curl, or PowerShell can be used to test the API.

Check the API:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/health"
```

Check the database:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/db-health"
```

Register a user:

```powershell
$body = @{
  full_name = "Shubham"
  email = "shubham@example.com"
  password = "Test@12345"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/api/auth/register" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Using curl:

```powershell
curl.exe -X POST "http://127.0.0.1:5000/api/auth/register" `
  -H "Content-Type: application/json" `
  -d '{\"full_name\":\"Shubham\",\"email\":\"shubham@example.com\",\"password\":\"Test@12345\"}'
```

No automated test suite is currently included.

## Development Notes

### Application Factory

`create_app()` in `app/__init__.py`:

1. Creates a Flask application.
2. Loads `Config`.
3. Initializes SQLAlchemy, migrations, JWT, and Bcrypt.
4. Registers health and authentication blueprints.

### Blueprint Prefixes

- Health routes use `/api`.
- Authentication routes use `/api/auth`.

### Password Handling

`register_user()` checks whether an email already exists, hashes the password with Bcrypt, and commits the new `User` model.

## Troubleshooting

### PostgreSQL connection failed

- Confirm PostgreSQL is running.
- Verify database name, host, port, username, and password.
- Ensure the database exists.
- Confirm the URI starts with `postgresql+psycopg://`.
- Test PostgreSQL separately from the API.

### Module not found

- Activate the virtual environment.
- Run `python -m pip install -r requirements.txt`.
- Run Python from the `Backend` directory.

### Migration command cannot find the application

Run migration commands from the `Backend` directory so `run.py`, `app`, and `config.py` are importable:

```powershell
cd "C:\Users\shubh\OneDrive\Desktop\Ecommerce\Backend"
flask --app run db upgrade
```

### PowerShell script execution is disabled

If virtual-environment activation is blocked, allow activation for the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\myenv\Scripts\Activate.ps1
```

### Port 5000 is in use

Stop the existing process or change the port in `run.py`, for example:

```python
app.run(debug=True, port=5001)
```

## Project Status

### Implemented

- [x] Python 3.11 virtual environment
- [x] Flask application factory
- [x] PostgreSQL and SQLAlchemy configuration
- [x] Flask-Migrate/Alembic setup
- [x] Initial `users` migration
- [x] Bcrypt password hashing
- [x] API health endpoint
- [x] Database health endpoint
- [x] User registration endpoint
- [x] Duplicate-email validation

### Planned

- [ ] Input validation and normalization
- [ ] Login endpoint
- [ ] Password verification
- [ ] JWT access and refresh tokens
- [ ] Authentication middleware
- [ ] Role-based authorization
- [ ] User profile endpoints
- [ ] Product CRUD
- [ ] Category management
- [ ] Shopping cart
- [ ] Checkout and orders
- [ ] Pagination and filtering
- [ ] Automated API tests
- [ ] CORS configuration
- [ ] Production deployment configuration

## Security

- Keep `.env` out of version control.
- Use a strong, unique `SECRET_KEY`.
- Replace sample credentials before running the project.
- Hash passwords instead of storing plaintext.
- Add strict email and password validation before production use.
- Disable Flask debug mode and the development server in production.
- Return database errors carefully in production; avoid exposing internals.
- Use HTTPS and secret management in deployed environments.
