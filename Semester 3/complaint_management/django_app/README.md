# Complaint Management System with Django

A local web version of the university complaint tracker. It uses Python 3.13,
Django 5.2, and SQLite. The Tkinter version is one directory above.

## Install and run

```bash
cd "/home/seyar/My Lesson/MyLesson/Programming/pythonProject/Semester 3/complaint_management/django_app"
../../.venv/bin/python -m pip install -r requirements.txt
../../.venv/bin/python manage.py migrate
../../.venv/bin/python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser. Stop the
local development server with Ctrl+C. Run `migrate` when setting up a new
copy of the project so Django can create the tables.

## Features

- Register a complaint using the name, phone, subject, and description fields.
- Assign a responsible person, choose Pending, In Progress, or Resolved, and
  optionally add resolution notes.
- Use the table to edit a record or open its delete confirmation page.
- Search by name, phone, subject, or status. Dashboard counts cover all records.
- Use Clear to return to a blank registration form with Pending selected.

## Database

The migration creates `complaints.db` in this folder. It contains the
`complaints` table with an automatically assigned integer `id`, the seven form
fields (`name`, `phone`, `subject`, `description`, `assigned_to`, `status`,
`resolution_notes`), and the automatically managed `created_at` and
`updated_at` timestamps. The desktop application has its own database.

## Important files and functions

- `complaints/models.py` defines the table, allowed statuses, and timestamps.
- `complaints/forms.py` defines the fields and validates submitted values.
- `dashboard()` handles registration. `render_dashboard()` uses Django ORM
  filters and aggregate counts to load the table and statistics.
- `edit_complaint()` loads and updates an existing record.
- `delete_complaint()` shows the confirmation page and deletes on form submission.
- `complaints/templates/` and `complaints/static/` hold the HTML and responsive CSS.
