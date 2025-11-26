import sqlite3
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk


DB_PATH = "students.db"


class StudentDatabase:
    """SQLite helper that encapsulates CRUD operations for the students table."""

    def __init__(self, path: str = DB_PATH) -> None:
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                enrollment TEXT NOT NULL,
                course TEXT NOT NULL,
                phone TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def fetch_all(self) -> list[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()

    def insert(self, name: str, enrollment: str, course: str, phone: str) -> int:
        cursor = self.conn.execute(
            """
            INSERT INTO students (name, enrollment, course, phone)
            VALUES (?, ?, ?, ?)
            """,
            (name, enrollment, course, phone),
        )
        self.conn.commit()
        return cursor.lastrowid

    def update(self, student_id: int, name: str, enrollment: str, course: str, phone: str) -> None:
        self.conn.execute(
            """
            UPDATE students
               SET name = ?, enrollment = ?, course = ?, phone = ?
             WHERE id = ?
            """,
            (name, enrollment, course, phone, student_id),
        )
        self.conn.commit()

    def delete(self, student_id: int) -> None:
        self.conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


class StudentDashboard:
    """Tkinter UI that manages student CRUD operations with a table dashboard."""

    columns = ("name", "enrollment", "course", "phone", "actions")

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.db = StudentDatabase()
        self.editing_id: int | None = None

        self._configure_window()
        self._configure_styles()
        self._build_header()
        self._build_form()
        self._build_table()
        self._load_students()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _configure_window(self) -> None:
        self.root.title("College Management Dashboard")
        self.root.geometry("900x600")
        self.root.configure(bg="#f4f6fb")
        self.root.minsize(800, 540)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(
            "Card.TFrame",
            background="#ffffff",
            relief="flat",
            borderwidth=1,
        )
        style.configure(
            "Accent.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=6,
        )
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=32,
            fieldbackground="#ffffff",
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#1f6feb",
            foreground="#ffffff",
            padding=6,
        )
        style.map(
            "Treeview.Heading",
            background=[("active", "#1a5ccc")],
        )

    def _build_header(self) -> None:
        header = ttk.Frame(self.root, style="Card.TFrame")
        header.pack(fill="x", padx=20, pady=(20, 10))

        title = ttk.Label(
            header,
            text="College Management Dashboard",
            font=("Segoe UI", 18, "bold"),
            background="#ffffff",
            foreground="#1f1f1f",
        )
        title.pack(anchor="w", padx=20, pady=10)

    def _build_form(self) -> None:
        form = ttk.Frame(self.root, style="Card.TFrame")
        form.pack(fill="x", padx=20, pady=(0, 15))

        self.name_var = tk.StringVar()
        self.enrollment_var = tk.StringVar()
        self.course_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        fields = [
            ("Student Name", self.name_var),
            ("Enrollment No.", self.enrollment_var),
            ("Course Name", self.course_var),
            ("Phone Number", self.phone_var),
        ]

        for idx, (label_text, var) in enumerate(fields):
            label = ttk.Label(
                form,
                text=label_text,
                background="#ffffff",
                font=("Segoe UI", 10, "bold"),
            )
            label.grid(row=idx // 2 * 2, column=idx % 2, sticky="w", padx=20, pady=(15, 5))

            entry = ttk.Entry(form, textvariable=var, width=30, font=("Segoe UI", 10))
            entry.grid(row=idx // 2 * 2 + 1, column=idx % 2, padx=20, pady=(0, 10), sticky="ew")

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        button_row = ttk.Frame(form, style="Card.TFrame")
        button_row.grid(row=4, column=0, columnspan=2, pady=10, padx=20, sticky="ew")

        self.add_btn = ttk.Button(
            button_row,
            text="Add Student",
            style="Accent.TButton",
            command=self._handle_add,
        )
        self.add_btn.pack(side="left")

        self.update_btn = ttk.Button(
            button_row,
            text="Update Student",
            style="Accent.TButton",
            command=self._handle_update,
            state="disabled",
        )
        self.update_btn.pack(side="left", padx=10)

        self.clear_btn = ttk.Button(
            button_row,
            text="Clear Form",
            command=self._clear_form,
        )
        self.clear_btn.pack(side="right")

    def _build_table(self) -> None:
        table_frame = ttk.Frame(self.root, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = self.columns
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        headings = {
            "name": "Student Name",
            "enrollment": "Enrollment No.",
            "course": "Course",
            "phone": "Phone Number",
            "actions": "Actions",
        }
        widths = {
            "name": 180,
            "enrollment": 140,
            "course": 140,
            "phone": 140,
            "actions": 160,
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, anchor="center", width=widths[col], stretch=False)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<ButtonRelease-1>", self._handle_tree_click)

    def _load_students(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        for student in self.db.fetch_all():
            self.tree.insert(
                "",
                "end",
                iid=str(student["id"]),
                values=(
                    student["name"],
                    student["enrollment"],
                    student["course"],
                    student["phone"],
                    "Edit | Delete",
                ),
            )

    def _handle_add(self) -> None:
        data = self._collect_form_data()
        if not data:
            return

        try:
            student_id = self.db.insert(**data)
            self.tree.insert(
                "",
                0,
                iid=str(student_id),
                values=(
                    data["name"],
                    data["enrollment"],
                    data["course"],
                    data["phone"],
                    "Edit | Delete",
                ),
            )
            self._clear_form()
        except sqlite3.IntegrityError as exc:
            messagebox.showerror("Database Error", f"Unable to add student.\n{exc}")

    def _handle_update(self) -> None:
        if self.editing_id is None:
            return

        data = self._collect_form_data()
        if not data:
            return

        self.db.update(self.editing_id, **data)
        self.tree.item(
            str(self.editing_id),
            values=(
                data["name"],
                data["enrollment"],
                data["course"],
                data["phone"],
                "Edit | Delete",
            ),
        )
        self._clear_form()

    def _handle_tree_click(self, event: tk.Event) -> None:
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return

        row_id = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)
        if not row_id or not column:
            return

        if column == f"#{len(self.columns)}":
            # Determine if Edit or Delete area was clicked.
            bbox = self.tree.bbox(row_id, "actions")
            if not bbox:
                return

            cell_x, _, cell_width, _ = bbox
            relative_x = event.x - cell_x
            if relative_x <= cell_width / 2:
                self._start_edit(row_id)
            else:
                self._delete_student(row_id)
        else:
            self._start_edit(row_id)

    def _start_edit(self, row_id: str) -> None:
        values = self.tree.item(row_id, "values")
        if not values:
            return

        self.editing_id = int(row_id)
        self.name_var.set(values[0])
        self.enrollment_var.set(values[1])
        self.course_var.set(values[2])
        self.phone_var.set(values[3])

        self.update_btn.config(state="normal")
        self.add_btn.config(state="disabled")

    def _delete_student(self, row_id: str) -> None:
        student_values = self.tree.item(row_id, "values")
        if not student_values:
            return

        confirm = messagebox.askyesno(
            "Delete Student",
            f"Are you sure you want to delete {student_values[0]}?",
        )
        if not confirm:
            return

        self.db.delete(int(row_id))
        self.tree.delete(row_id)

        if self.editing_id == int(row_id):
            self._clear_form()

    def _collect_form_data(self) -> dict[str, str] | None:
        name = self.name_var.get().strip()
        enrollment = self.enrollment_var.get().strip()
        course = self.course_var.get().strip()
        phone = self.phone_var.get().strip()

        if not all([name, enrollment, course, phone]):
            messagebox.showwarning("Missing Data", "Please fill in all fields.")
            return None

        if not phone.isdigit() or len(phone) < 7:
            messagebox.showwarning("Invalid Phone", "Enter a valid phone number.")
            return None

        return {
            "name": name,
            "enrollment": enrollment,
            "course": course,
            "phone": phone,
        }

    def _clear_form(self) -> None:
        self.name_var.set("")
        self.enrollment_var.set("")
        self.course_var.set("")
        self.phone_var.set("")

        self.editing_id = None
        self.update_btn.config(state="disabled")
        self.add_btn.config(state="normal")

    def _on_close(self) -> None:
        self.db.close()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    StudentDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()


