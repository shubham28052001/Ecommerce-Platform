# Ecommerce Backend

A Flask REST API for ecommerce account management. The backend currently provides user registration, email verification, login, access-token refresh, logout with token revocation, health checks, and database health checks.

## Technology Stack

- Python 3.11
- Flask
- PostgreSQL
- SQLAlchemy and Flask-SQLAlchemy
- Flask-Migrate and Alembic
- Flask-JWT-Extended
- Flask-Bcrypt
- Flask-Mail
- ItsDangerous
- python-dotenv
- Psycopg

## Features Implemented

- Flask application factory
- PostgreSQL database connection
- SQLAlchemy user and token-blocklist models
- Alembic database migrations
- Bcrypt password hashing
- Duplicate-email validation
- Email-verification token generation
- Verification email delivery through Flask-Mail
- Login with access and refresh JWTs
- Active-account and verified-email checks
- Access-token refresh
- Logout that revokes access and refresh tokens
- API and database health endpoints
- Email delivery test endpoint

## Project Structure

```text
Backend/
├── app/
│   ├── models/
│   │   ├── token_blocklist.py
│   │   └── user.py
│   ├── routes/
│   │   ├── auth.py
│   │   └── health.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── email_service.py
│   │   └── token_service.py
│   ├── templates/
│   │   └── emails/
│   │       └── verify_email.html
│   ├── __init__.py
│   └── extensions.py
├── migrations/
│   └── versions/
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Prerequisites

- Windows 10 or 11
- Python 3.11
- PostgreSQL
- A mail account or SMTP service for verification emails

## Installation

Open PowerShell in the backend directory:

```powershell
cd "C:\Users\shubh\OneDrive\Desktop\Ecommerce\Backend"
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv myenv
.\myenv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the `Backend` directory:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
JWT_SECRET_KEY=replace-with-a-different-long-random-secret
Database_URI=postgresql+psycopg://postgres:password@localhost:5432/ECommerce

MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-smtp-username
MAIL_PASSWORD=your-smtp-password
MAIL_DEFAULT_SENDER=your-application-email@example.com
```

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs email-verification tokens and configures Flask |
| `JWT_SECRET_KEY` | Signs access and refresh JWTs |
| `Database_URI` | PostgreSQL SQLAlchemy connection URI |
| `MAIL_SERVER` | SMTP server hostname |
| `MAIL_PORT` | SMTP server port |
| `MAIL_USE_TLS` | Enables SMTP TLS when set to `True` |
| `MAIL_USERNAME` | SMTP username |
| `MAIL_PASSWORD` | SMTP password |
| `MAIL_DEFAULT_SENDER` | Sender address used by Flask-Mail |

Do not commit `.env` or real credentials.

## Database Setup

Create the PostgreSQL database:

```sql
CREATE DATABASE "ECommerce";
```

Apply the existing migrations:

```powershell
flask --app run db upgrade
```

The migration chain creates:

1. The `users` table
2. User profile and account fields
3. The `token_blocklist` table

### Migration Commands

```powershell
# Show the current migration
flask --app run db current

# Show migration history
flask --app run db history

# Generate a migration after model changes
flask --app run db migrate -m "Describe the change"

# Apply pending migrations
flask --app run db upgrade

# Revert the latest migration
flask --app run db downgrade
```

## Run the Application

Start the development server:

```powershell
python run.py
```

The API is available at:

```text
http://127.0.0.1:5000
```

The Flask CLI is also supported:

```powershell
flask --app run run
```

Do not use Flask debug mode or the development server in production.

## API Reference

All responses use JSON.

### Health

```http
GET /api/health
```

```json
{
  "success": true,
  "message": "API is healthy"
}
```

### Database Health

```http
GET /api/db-health
```

```json
{
  "success": true,
  "message": "Database connection is healthy"
}
```

### Test Email

```http
GET /api/test-email
```

This endpoint sends a test message to the recipient configured in `app/routes/health.py`.

## Products API

Product routes require an access token unless stated otherwise.

### Create Product

```http
POST /api/products/
Authorization: Bearer <access_token>
Content-Type: application/json
```

Admin access is required. Send the product fields:

```json
{
  "name": "Example product",
  "slug": "example-product",
  "sku": "EXAMPLE-001",
  "description": "A sample product",
  "price": 19.99,
  "compare_at_price": null,
  "stock_quantity": 10,
  "brand": null,
  "weight": null,
  "weight_unit": null,
  "status": "active"
}
```

### Get All Products

```http
GET /api/products/
Authorization: Bearer <access_token>
```

Returns products ordered by creation date. Admins can see products in any status; other users see active products only.

### Get Product by ID

```http
GET /api/products/<product_id>
Authorization: Bearer <access_token>
```

Returns the product when it exists and is visible to the authenticated user. Admins can retrieve products in any status; other users can retrieve active products only. A missing or inaccessible product returns `404`.

```json
{
  "success": true,
  "product": {
    "id": 1,
    "name": "Example product",
    "slug": "example-product",
    "sku": "EXAMPLE-001",
    "description": null,
    "price": "19.99",
    "compare_at_price": null,
    "stock_quantity": 10,
    "brand": null,
    "status": "active"
  }
}
```

### Update Product

```http
PATCH /api/products/<product_id>
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Admin access is required. Send one or more fields to update; omitted fields stay unchanged. Updatable fields are `name`, `slug`, `description`, `sku`, `price`, `compare_at_price`, `stock_quantity`, `brand`, `weight`, `weight_unit`, and `status`.

```json
{
  "price": 24.99,
  "stock_quantity": 8
}
```

An unknown field or empty request returns `400`. A product ID that does not exist returns `404`.

### Delete Product

```http
DELETE /api/products/<product_id>
Authorization: Bearer <admin_access_token>
```

Admin access is required. This soft-deletes the product by setting its status to `archived`; the product remains in the database and can still be viewed by admins. A product ID that does not exist returns `404`.

## Product Variants API

### Get Product Variants

```http
GET /api/products/<product_id>/variants/
Authorization: Bearer <access_token>
```

Returns variants for an accessible product. Customers see only active variants of active products; admins can see inactive variants and variants belonging to products in any status.

### Get Product Variant by ID

```http
GET /api/products/<product_id>/variants/<variant_id>
Authorization: Bearer <access_token>
```

Returns a variant when it belongs to the requested product and is visible to the authenticated user.

### Create Product Variant

```http
POST /api/products/<product_id>/variants/
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Admin access is required. `sku` and `price` are required.

```json
{
  "sku": "PHONE-BLACK-128",
  "price": 499.99,
  "stock_quantity": 10,
  "image": null,
  "is_active": true
}
```

### Update Product Variant

```http
PATCH /api/products/<product_id>/variants/<variant_id>
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Admin access is required. Send one or more of `sku`, `price`, `stock_quantity`, `image`, and `is_active`.

```json
{
  "price": 459.99,
  "stock_quantity": 8
}
```

Unknown fields or invalid values return `400`; duplicate SKUs return `409`; a missing product or variant returns `404`.

### Delete Product Variant

```http
DELETE /api/products/<product_id>/variants/<variant_id>
Authorization: Bearer <admin_access_token>
```

Admin access is required. This soft-deletes the variant by setting `is_active` to `false`.

## Categories API

### Get All Categories

```http
GET /api/categories/
Authorization: Bearer <access_token>
```

Returns categories ordered by creation date. Admins can see all categories; other users see active categories only.

### Get Single Category

```http
GET /api/categories/<id>
Authorization: Bearer <access_token>
```

Returns the requested category if it exists and is visible to the authenticated user. Admins can see inactive categories; other users can see active categories only. A missing or inactive category returns `404` to non-admin users.

### Create Category

```http
POST /api/categories/
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Admin access is required. `name` and `slug` are required; the remaining fields are optional.

```json
{
  "name": "Electronics",
  "slug": "electronics",
  "description": "Electronic devices and accessories",
  "image": null,
  "parent_id": null,
  "is_active": true
}
```

Duplicate names or slugs return `409`. A nonexistent parent category returns `404`.

### Update Category

```http
PATCH /api/categories/<id>
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Admin access is required. Send one or more category fields to update; omitted fields stay unchanged. Updatable fields are `name`, `slug`, `description`, `image`, `parent_id`, and `is_active`.

```json
{
  "name": "Mobile Phones",
  "is_active": false
}
```

Invalid fields or parent cycles return `400`; duplicate names or slugs return `409`; a missing category or parent returns `404`.

### Archive Category

```http
DELETE /api/categories/<id>
Authorization: Bearer <admin_access_token>
```

Admin access is required. This soft-archives the category by setting `is_active` to `false`; the category remains in the database and is still visible to admins. A category ID that does not exist returns `404`.

## Authentication API

### Register

```http
POST /api/auth/register
Content-Type: application/json
```

```json
{
  "full_name": "Shubham",
  "email": "shubham@example.com",
  "password": "Test@12345"
}
```

Response:

```json
{
  "success": true,
  "message": "Registration successful. Please verify your email.",
  "data": {
    "user": {
      "id": 1,
      "full_name": "Shubham",
      "email": "shubham@example.com",
      "is_verified": false
    },
    "email_sent": true
  }
}
```

Duplicate emails return `400` with:

```json
{
  "success": false,
  "message": "Email already exists"
}
```

### Verify Email

```http
GET /api/auth/verify-email/<token>
```

Successful verification returns:

```json
{
  "success": true,
  "message": "Email verified successfully"
}
```

The verification token expires after 15 minutes.

### Login

```http
POST /api/auth/login
Content-Type: application/json
```

```json
{
  "email": "shubham@example.com",
  "password": "Test@12345"
}
```

The response includes user details and both tokens:

- Access token expires after 1 hour
- Refresh token expires after 7 days

Login returns `403` when the email is not verified or the account is inactive.

### Current User

```http
GET /api/auth/me
Authorization: Bearer <access_token>
```

Returns the authenticated user's profile details.

### Refresh Access Token

```http
POST /api/auth/refresh-token
Authorization: Bearer <refresh_token>
```

The refresh route requires a valid refresh JWT and returns a new access token.

### Logout

```http
POST /api/auth/logout
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "refresh_token": "<refresh_token>"
}
```

The access and refresh JWT IDs are stored in `token_blocklist`, so both tokens are revoked. Revoked tokens are rejected by Flask-JWT-Extended.

## Endpoint Summary

| Method | Endpoint | Access |
|---|---|---|
| `GET` | `/api/health` | Public |
| `GET` | `/api/db-health` | Public |
| `GET` | `/api/test-email` | Public |
| `GET` | `/api/categories/` | Access token |
| `GET` | `/api/categories/<id>` | Access token |
| `POST` | `/api/categories/` | Admin access token |
| `PATCH` | `/api/categories/<id>` | Admin access token |
| `DELETE` | `/api/categories/<id>` | Admin access token |
| `POST` | `/api/products/` | Admin access token |
| `GET` | `/api/products/` | Access token |
| `GET` | `/api/products/<product_id>` | Access token |
| `PATCH` | `/api/products/<product_id>` | Admin access token |
| `DELETE` | `/api/products/<product_id>` | Admin access token |
| `POST` | `/api/auth/register` | Public |
| `GET` | `/api/auth/verify-email/<token>` | Public |
| `POST` | `/api/auth/login` | Public |
| `GET` | `/api/auth/me` | Access token |
| `POST` | `/api/auth/refresh-token` | Refresh token |
| `POST` | `/api/auth/logout` | Access token |

## User Model

The `User` model maps to the `users` table.

| Column | Type | Notes |
|---|---|---|
| `id` | Integer | Primary key |
| `full_name` | String(100) | Required |
| `email` | String(100) | Unique and required |
| `phone_number` | String(15) | Unique and optional |
| `password_hash` | String(200) | Required; stores a Bcrypt hash |
| `profile_image` | String(255) | Optional |
| `role` | String(50) | Defaults to `customer` |
| `is_active` | Boolean | Defaults to `true` |
| `is_verified` | Boolean | Defaults to `false` |
| `created_at` | DateTime with timezone | UTC creation time |
| `updated_at` | DateTime with timezone | UTC update time |
| `last_login_at` | DateTime with timezone | Set on successful login |

## Testing the API

Health check:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/health"
```

Database health check:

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

Login:

```powershell
$body = @{
  email = "shubham@example.com"
  password = "Test@12345"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/api/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

No automated test suite is currently included.

## Troubleshooting

### Database connection fails

- Confirm PostgreSQL is running.
- Confirm the database `ECommerce` exists.
- Verify the username, password, host, port, and database name.
- Confirm `Database_URI` starts with `postgresql+psycopg://`.

### Module is missing

Activate the virtual environment and install dependencies:

```powershell
.\myenv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Migration application fails

Run migration commands from the `Backend` directory:

```powershell
cd "C:\Users\shubh\OneDrive\Desktop\Ecommerce\Backend"
flask --app run db upgrade
```

### PowerShell activation is blocked

Allow activation for the current process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\myenv\Scripts\Activate.ps1
```

### Verification email is not delivered

- Verify the SMTP environment variables.
- Confirm the SMTP service allows the configured account.
- Check that `MAIL_USE_TLS` matches the SMTP server requirements.
- Review email-service errors in the application console.

## Security Notes

- Keep `.env` outside version control.
- Use separate, strong values for `SECRET_KEY` and `JWT_SECRET_KEY`.
- Store passwords only as Bcrypt hashes.
- Keep email-verification tokens short-lived.
- Reject inactive accounts and unverified emails during login.
- Revoke logged-out access and refresh tokens.
- Replace the test-email recipient before deployment.
- Disable debug mode and add production-grade secret and SMTP configuration before deployment.
