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

````powershell
git clone https://github.com/Sive98/News_Application.git
cd News_Application
```

## Create and activate a virtual environment

````powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Environment configuration

Copy the example environment file:

````powershell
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

### 1. Start MariaDB on Windows

Ensure MariaDB Server is installed and running.

Open PowerShell and check the service:

````powershell
Get-Service *MariaDB*
```

If the service is stopped, open PowerShell as Administrator and start it using its actual service name. For example:

````powershell
Start-Service MariaDB
```

### 2. Create the database and application user

Open the MariaDB command-line client:

````powershell
mariadb -u root -p
```

Execute the following SQL commands. Replace the example password with a strong password of your own:

```sql
CREATE DATABASE news_application
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER 'news_user'@'localhost'
    IDENTIFIED BY 'CHANGE_THIS_PASSWORD';

GRANT ALL PRIVILEGES ON news_application.*
    TO 'news_user'@'localhost';

FLUSH PRIVILEGES;
```

Exit MariaDB:

```sql
EXIT;
```

### 3. Configure database environment variables

Update the database settings in your `.env` file:

```env
MYSQL_DATABASE=news_application
MYSQL_USER=news_user
MYSQL_PASSWORD=CHANGE_THIS_PASSWORD
MYSQL_HOST=localhost
MYSQL_PORT=3306
```

Use the same password configured when creating the MariaDB user.

### 4. Apply database migrations

From the project directory, run:

````powershell
python manage.py migrate
```

### 5. Create an administrator account

Run:

````powershell
python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

## User and role management

Users have one of three application roles:

- **Reader:** Views approved content and subscribes to publishers and journalists.
- **Journalist:** Creates and manages their own articles and newsletters.
- **Editor:** Reviews, approves, updates and deletes articles and newsletters.

### Create an Editor account

1. Log in to Django admin at `http://127.0.0.1:8000/admin/`.
2. Open **Accounts > Users**.
3. Select **Add user**.
4. Enter the username and password.
5. Set the application role to **Editor**.
6. Save the account.

The application automatically assigns the user to the matching Django group.

### Create a Publisher

1. Log in to Django admin.
2. Open **Publishers > Publishers**.
3. Select **Add publisher**.
4. Enter the publisher name and description.
5. Assign the relevant editors and journalists.
6. Save the publisher.

A Publisher is an organisation rather than a user account or application role. Create individual Editor and Journalist accounts first, then associate them with the publisher.

## Run the application

````powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Run automated tests

````powershell
python manage.py test
python -m flake8
```




## Documentation and Design

The project includes Sphinx documentation covering requirements, user roles, database design and front-end design.

Visual diagrams include:
- Use-case diagram
- Article approval sequence diagram
- Entity relationship diagram

Editable Mermaid sources and SVG diagrams are available in the `diagrams/` directory.

### Build the documentation

Run:
```powershell
python -m sphinx -b html docs/source docs/build/html
```

Open `docs/build/html/index.html` in a browser.
