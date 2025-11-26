# College Management Dashboard (Tkinter)

This project is a lightweight college management dashboard built with Tkinter. It keeps student records locally in SQLite and offers a fully interactive CRUD workflow with a modern-looking table view and action controls.

## Features

- Tkinter desktop UI with a card-based layout and custom styles.
- Student table lists name, enrollment number, course, phone, and an action column.
- `Edit | Delete` control per row; table cells stay read-only and edits happen through the form.
- Client-side validation (required fields, simple phone number check).
- Data persists in `students.db` via SQLite.

## Requirements

- Python 3.11+ (3.8+ should work, but 3.11 is recommended).
- Tkinter ships with standard Python installers; no extra dependencies are needed.

## Running the app

1. Open a terminal in `C:\Users\Rajsh\projects\cursor_project`.
2. (Optional) Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Start the dashboard:
   ```powershell
   python app.py
   ```

The first run will auto-create `students.db` with a `students` table. Existing data stays intact across sessions.

## Using the dashboard

1. Fill out the student form (all fields are required) and click **Add Student**.
2. Each row shows an `Edit | Delete` action column:
   - Click the left side (`Edit`) to load the record into the form and unlock the **Update Student** button.
   - Click the right side (`Delete`) to remove the record after confirming.
3. While editing, **Add Student** is disabled to prevent accidental inserts. Click **Clear Form** to cancel editing.

## Project structure

```
cursor_project/
├── app.py        # Tkinter application and SQLite helper
├── students.db   # SQLite database (auto-created if missing)
└── README.md     # This guide
```

Feel free to customize the UI or extend the schema (e.g., addresses, semesters) inside `app.py`. The `StudentDatabase` class centralizes all database logic to make that easier.


