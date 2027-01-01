News Application
================

Project Overview
----------------

The News Application is a Django-based web platform that allows users to
access and manage news articles through role-based functionality.

The application supports three main user roles:

* **Reader:** Reads approved articles, views newsletters and manages subscriptions.
* **Journalist:** Creates and manages articles and newsletters.
* **Editor:** Reviews and approves articles and manages editorial content.

Publishers are organisations associated with journalists, editors and
articles.

Main Features
-------------

* User registration and authentication.
* Role-based access control.
* Article creation, editing and management.
* Article review and approval workflows.
* Automatic approval reset when approved article content changes.
* Reader subscriptions to publishers and journalists.
* Newsletter creation and management.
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

The following sections provide documentation for the Django applications
and their functionality.

Documentation Contents
----------------------

.. toctree::
   :maxdepth: 2
   :caption: Application Modules:

   accounts
   articles
   api
   newsletters
   publishers
   configuration
   requirements_and_design
