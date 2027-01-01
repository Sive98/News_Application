Requirements and Front-End Design
==================================

1. Project Purpose
------------------

The News Application is a Django-based news platform that allows readers
to access approved news content, journalists to create articles and
newsletters, and editors to manage the article approval process.

The application uses MariaDB for persistent data storage and Django REST
Framework for API functionality.

2. User Roles and Responsibilities
----------------------------------

Reader
~~~~~~

* Register and log in to the application.
* View approved articles.
* View newsletters.
* Subscribe to publishers.
* Subscribe to journalists.
* Manage personal subscriptions.

Journalist
~~~~~~~~~~

* Create articles.
* Edit and manage their own articles.
* Create newsletters.
* Associate articles with newsletters.
* Work with publishers they are associated with.

Editor
~~~~~~

* Review submitted articles.
* Approve articles.
* Manage articles and newsletters.
* Manage the editorial approval process.

Publisher
~~~~~~~~~

A publisher represents an organisation rather than an application user
role. Publishers can be associated with editors and journalists and can
be linked to published articles.

3. Functional Requirements
--------------------------

Account Management
~~~~~~~~~~~~~~~~~~

* The application must support user registration and authentication.
* Each user must have an application role.
* Users must be assigned to the corresponding Django role group.
* Readers must be able to manage publisher and journalist subscriptions.

Article Management
~~~~~~~~~~~~~~~~~~

* Journalists must be able to create and manage articles.
* Articles must contain a title and content.
* Articles may be associated with a publisher.
* New articles must remain unapproved until approved by an editor.
* Editors must be able to approve articles.
* Changes to an approved article's title or content must reset its
  approval status.

Newsletter Management
~~~~~~~~~~~~~~~~~~~~~

* Journalists and editors must be able to create newsletters.
* Newsletters must contain a title and description.
* A newsletter may contain multiple articles.
* Users must be able to view newsletter information.

Publisher Management
~~~~~~~~~~~~~~~~~~~~

* Publishers must have a unique name.
* Publishers may have a description.
* Publishers must support associations with editors and journalists.
* Articles may be associated with publishers.

API Functionality
~~~~~~~~~~~~~~~~~

* The application must expose REST API endpoints.
* Approved article events must be recorded.
* Internal API access must use the configured authentication mechanism.

4. Non-Functional Requirements
------------------------------

Security
~~~~~~~~

* Passwords must be managed through Django authentication.
* Role-based permissions must restrict access to protected operations.
* Sensitive configuration values must be stored in environment variables.
* Database credentials and secret keys must not be committed to GitHub.

Reliability
~~~~~~~~~~~

* Application data must be stored in MariaDB.
* Database changes must be managed through Django migrations.
* Article approval status must remain consistent when article content changes.

Maintainability
~~~~~~~~~~~~~~~

* The application must use a modular Django project structure.
* Models, views, templates and URL configurations must be separated
  according to application responsibilities.
* Automated tests must support verification of application behaviour.

5. Front-End Design Plan
------------------------

The front end uses Django templates with a shared base layout.

Shared Layout
~~~~~~~~~~~~~

The ``base.html`` template provides the common page structure and
navigation used throughout the application.

Account Pages
~~~~~~~~~~~~~

* ``accounts/login.html`` provides the login interface.
* ``accounts/register.html`` provides user registration.
* ``accounts/subscriptions.html`` allows readers to manage subscriptions.

Article Pages
~~~~~~~~~~~~~

* ``articles/list.html`` displays the article listing.
* ``articles/detail.html`` displays an individual article.
* ``articles/form.html`` supports article creation and editing.

Newsletter Pages
~~~~~~~~~~~~~~~~

* ``newsletters/list.html`` displays available newsletters.
* ``newsletters/detail.html`` displays newsletter information.
* ``newsletters/form.html`` supports newsletter creation and editing.
* ``newsletters/confirm_delete.html`` provides a deletion confirmation.

Publisher Pages
~~~~~~~~~~~~~~~

* ``publishers/list.html`` displays publishers.
* ``publishers/detail.html`` displays publisher information.

Navigation and Access
~~~~~~~~~~~~~~~~~~~~~

The shared navigation should provide access to relevant sections of the
application according to the user's authentication status and role.

Forms should provide clear labels, validation feedback and submission
controls. Destructive actions should provide confirmation where appropriate.

6. Data Design
--------------

The application uses the following main models:

* **User:** Stores account information, application role and reader
  subscriptions.
* **Article:** Stores article content, author, optional publisher and
  approval information.
* **Newsletter:** Stores newsletter information, author and associated
  articles.
* **Publisher:** Stores publication information and associations with
  editors and journalists.
* **ApprovedArticleLog:** Records approved article events.

The relationships between these models are represented in the entity
relationship diagram in the project's ``diagrams`` directory.

7. Design Diagrams
------------------

The project includes the following design diagrams:

* Article approval sequence diagram.
* Entity relationship diagram.
* User use-case diagram.

The Mermaid source files are maintained in the ``diagrams`` directory.
Visual diagram exports are maintained alongside the source files.


8. Visual Design Diagrams
-------------------------

Use-Case Diagram
~~~~~~~~~~~~~~~~

The use-case diagram illustrates the main interactions between readers,
journalists, editors and publisher organisations.

.. image:: _static/diagrams/use_case.svg
   :alt: News Application use-case diagram
   :width: 100%
   :align: center

Article Approval Sequence Diagram
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The sequence diagram illustrates how an editor approves an article and
how the application processes notifications and approval logging.

.. image:: _static/diagrams/article_approval_sequence.svg
   :alt: Article approval sequence diagram
   :width: 100%
   :align: center

Entity Relationship Diagram
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The entity relationship diagram illustrates the main application models
and their relationships.

.. image:: _static/diagrams/er_diagram.svg
   :alt: News Application entity relationship diagram
   :width: 100%
   :align: center
