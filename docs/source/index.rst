News Application
================

Project Overview
----------------

The News Application is a Django-based web platform that allows users to
access and manage news articles through role-based functionality.

The application supports four main user roles:

* **Reader:** Reads articles and manages subscriptions.
* **Journalist:** Creates and manages news articles.
* **Editor:** Reviews and approves submitted articles.
* **Publisher:** Oversees the publication process.

Main Features
-------------

* User registration and authentication.
* Role-based access control.
* Article creation, editing, and management.
* Article review and approval workflows.
* Reader subscriptions.
* Newsletter functionality.
* REST API endpoints for approved articles.
* Environment-based application configuration.
* MariaDB database integration.

Technology Stack
----------------

* Python
* Django
* Django REST Framework
* MariaDB
* Sphinx

Installation
------------

1. Clone the project repository.
2. Create and activate a Python virtual environment.
3. Install the project dependencies:

   .. code-block:: console

      python -m pip install -r requirements.txt

4. Create a local ``.env`` file using ``.env.example`` as a reference.
5. Apply database migrations:

   .. code-block:: console

      python manage.py migrate

6. Start the development server:

   .. code-block:: console

      python manage.py runserver

Building the Documentation
--------------------------

Generate the HTML documentation using:

.. code-block:: console

   python -m sphinx -b html docs/source docs/build/html

The generated documentation can be opened from
``docs/build/html/index.html``.

API Documentation
-----------------

The following sections provide automatically generated API documentation
for the Django applications.

.. toctree::
   :maxdepth: 2
   :caption: Application Modules:

   accounts
   articles
   api
   newsletters
   publishers
   configuration
