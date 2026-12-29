# News Application Capstone

A Django news platform for readers, independent journalists, publishers, and editors. It includes role-based access, article approval, newsletters, a token-authenticated REST API, approval notifications, and automated tests.

## Requirements

- Python 3.10+
- MariaDB
- Django 5.2
- Django REST Framework 3.16
- Requests
- mysqlclient
- python-dotenv

## Clone and enter the project

```powershell
git clone https://github.com/Sive98/News_Application.git
cd News_Application
```

## Create and activate a virtual environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Environment configuration

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and provide your MariaDB database credentials and secure secret values. Never commit `.env` to GitHub.

The application requires these environment variables:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `MYSQL_DATABASE`
- `MYSQL_USER`
- `MYSQL_PASSWORD`
- `MYSQL_HOST`
- `MYSQL_PORT`
- `EMAIL_BACKEND`
- `DEFAULT_FROM_EMAIL`
- `INTERNAL_API_SECRET`
- `INTERNAL_API_URL`

## Database setup

Create the MariaDB database and database user. Ensure the user has the necessary privileges on the application database.

Run:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

## Run the application

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Run automated tests

```powershell
python manage.py test
python -m flake8
```

## Roles

- **Reader:** View approved content and subscribe to publishers and journalists.
- **Journalist:** Create and manage their own articles and newsletters.
- **Editor:** Review, approve, update and delete articles and newsletters.
- **Publisher:** An organisation model, not a user role. Publisher membership is managed through the Publisher admin interface.

Users are assigned to the Django group matching their role when saved. Group permissions are configured by `accounts` signals.

## API authentication

Obtain a DRF token:

```http
POST /api/token/
Content-Type: application/json

{"username": "reader1", "password": "your-password"}
```

Send the returned token on subsequent requests:

```http
Authorization: Token <token>
```

## Main API endpoints

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/articles/` | Authenticated users; approved articles |
| GET | `/api/articles/subscribed/` | Readers; subscribed publishers/journalists |
| GET | `/api/articles/<id>/` | Authenticated users; approved articles, or own/editor content |
| POST | `/api/articles/` | Journalists |
| PUT/PATCH | `/api/articles/<id>/` | Article author or editor |
| DELETE | `/api/articles/<id>/` | Article author or editor |
| GET/POST | `/api/newsletters/` | Authenticated read; journalists/editors create |
| GET/PUT/PATCH/DELETE | `/api/newsletters/<id>/` | Author or editor for changes |
| GET | `/api/publishers/` | Authenticated users |
| GET | `/api/users/` | Editor only |
| POST | `/api/approved/` | Internal approval integration; authenticated service call |

## Approval workflow

Editors approve articles through the web interface or Django admin. The approval signal emails the article to relevant journalist and/or publisher subscribers and sends a POST request to the project's `/api/approved/` endpoint.

The endpoint validates a shared secret and persists each event as an `ApprovedArticleLog` database record. Integration failures are logged and do not roll back the editor's approval. The endpoint is protected by the `X-Internal-Secret` header.

Configure `INTERNAL_API_SECRET` in `.env` with a secure value.

## Email configuration

The default backend is Django's console email backend, so approval emails appear in the runserver terminal. Configure an alternative email backend through the `EMAIL_BACKEND` environment variable for real delivery.

## Design notes

- The custom user model is established before the initial migrations.
- Reader subscriptions and publisher memberships use separate many-to-many relationships.
- Articles have a required journalist author and an optional publisher.
- Newsletter/article membership is many-to-many.
- Only approved articles are exposed through public reader-facing API list endpoints.
- MariaDB is the configured application database.
