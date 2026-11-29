# Complaint Management System

A university homework project built with Python 3.13, Tkinter, ttk, and SQLite.

## Installation and launch

The project uses the existing Semester 3 virtual environment. On Ubuntu 25.10, install Tkinter for Python 3.13 if the import check fails.

```bash
"/home/seyar/My Lesson/MyLesson/Programming/pythonProject/Semester 3/.venv/bin/python" -m tkinter
sudo apt install python3.13-tk
```

The import check opens a small demo window when Tkinter is available. Close it and run the application from any directory in a graphical desktop session.

```bash
"/home/seyar/My Lesson/MyLesson/Programming/pythonProject/Semester 3/.venv/bin/python" "/home/seyar/My Lesson/MyLesson/Programming/pythonProject/Semester 3/complaint_management/main.py"
```

## Using the application

- Enter a name, phone number, subject, and description, then click **Add**. Assignment and resolution notes are optional. New forms start with **Pending** selected.
- Select a table row to load its full details, including the description and resolution notes. Change the details or choose **Pending**, **In Progress**, or **Resolved**, then click **Update**.
- Click **Delete** and confirm to remove the selected complaint. Click **Clear** to reset the form and deselect the row.
- Type into **Search** to filter by name, phone, subject, or status. Click **Reset** to display all records. The dashboard counts all saved complaints, including those outside the current search.
- Use the vertical and horizontal scrollbars to see more records and columns. Row colors and status labels indicate each complaint's current status.
- Add, Update, and confirmed Delete save immediately. Text typed into the form is saved when you click Add or Update.

## Database

The application automatically creates `complaints.db` beside `main.py`. The `complaints` table contains these columns.

| Column | Purpose |
| --- | --- |
| `id` | Auto-incrementing integer primary key |
| `name`, `phone` | Required contact information stored as text |
| `subject`, `description` | Required complaint details |
| `assigned_to` | Optional name of the responsible person |
| `status` | Pending, In Progress, or Resolved |
| `resolution_notes` | Optional notes about the outcome |
| `created_at`, `updated_at` | Local timestamps stored as text |

## Important functions

- `main()` opens the window and database and closes the database when the application exits.
- `create_table()` creates the table on first use.
- `add_complaint()`, `update_complaint()`, and `delete_complaint()` perform and commit the corresponding database operations using SQL parameters.
- `find_complaints()` searches the four supported fields. `get_complaint()` retrieves the selected record.
- `get_statistics()` counts complaints by status for the dashboard.
- `build_interface()` creates the widgets and connects the buttons and search field to the form and database functions.

## Django web version

The [Django version](django_app/README.md) runs in a browser and has its own
SQLite database. Its README includes setup and launch commands.
