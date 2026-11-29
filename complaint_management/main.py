"""A Tkinter desktop application for tracking university complaints."""

from datetime import datetime
from pathlib import Path
import sqlite3

DATABASE_PATH = Path(__file__).resolve().with_name("complaints.db")
STATUSES = ("Pending", "In Progress", "Resolved")
STATUS_COLORS = {
    "Pending": ("#fff3d6", "#724800"),
    "In Progress": ("#e8f1ff", "#164b92"),
    "Resolved": ("#e4f5ec", "#175c3a"),
}


# Database functions are kept separate so they can be used without the GUI.
def create_table(database):
    with database:
        database.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                assigned_to TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'In Progress', 'Resolved')),
                resolution_notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def timestamp():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def add_complaint(database, values):
    now = timestamp()
    with database:
        cursor = database.execute("""
            INSERT INTO complaints
                (name, phone, subject, description, assigned_to, status,
                 resolution_notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (*values, now, now))
    return cursor.lastrowid


def update_complaint(database, complaint_id, values):
    with database:
        cursor = database.execute("""
            UPDATE complaints
            SET name = ?, phone = ?, subject = ?, description = ?,
                assigned_to = ?, status = ?, resolution_notes = ?, updated_at = ?
            WHERE id = ?
        """, (*values, timestamp(), complaint_id))
    return cursor.rowcount > 0


def delete_complaint(database, complaint_id):
    with database:
        cursor = database.execute(
            "DELETE FROM complaints WHERE id = ?", (complaint_id,)
        )
    return cursor.rowcount > 0


def find_complaints(database, search=""):
    # Escape LIKE wildcards so the search matches the text the user typed.
    search = search.strip().replace("!", "!!").replace("%", "!%").replace("_", "!_")
    pattern = f"%{search}%"
    return database.execute("""
        SELECT * FROM complaints
        WHERE name LIKE ? ESCAPE '!' OR phone LIKE ? ESCAPE '!'
           OR subject LIKE ? ESCAPE '!' OR status LIKE ? ESCAPE '!'
        ORDER BY id DESC
    """, (pattern,) * 4).fetchall()


def get_complaint(database, complaint_id):
    return database.execute(
        "SELECT * FROM complaints WHERE id = ?", (complaint_id,)
    ).fetchone()


def get_statistics(database):
    counts = dict(database.execute(
        "SELECT status, COUNT(*) FROM complaints GROUP BY status"
    ).fetchall())
    return {
        "Total": sum(counts.values()),
        **{status: counts.get(status, 0) for status in STATUSES},
    }


def build_interface(root, database):
    import tkinter as tk
    from tkinter import messagebox, ttk

    root.title("Complaint Management System")
    root.geometry("1120x720")
    root.minsize(780, 620)
    root.configure(background="#edf2f8")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(1, weight=1)

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", rowheight=27)
    style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))
    style.map("Treeview", background=[("selected", "#2459a3")],
              foreground=[("selected", "#ffffff")])
    style.configure("Accent.TButton", background="#2459a3", foreground="white")
    style.map("Accent.TButton", background=[("active", "#194783")])

    header = tk.Frame(root, background="#142844")
    header.grid(row=0, column=0, sticky="ew")
    tk.Label(
        header, text="Complaint Management System", background="#142844",
        foreground="white", font=("TkDefaultFont", 21, "bold"),
    ).pack(anchor="w", padx=22, pady=15)

    content = ttk.Frame(root, padding=14)
    content.grid(row=1, column=0, sticky="nsew")
    content.columnconfigure(0, weight=1)
    content.rowconfigure(1, weight=1)

    cards = ttk.Frame(content)
    cards.grid(row=0, column=0, sticky="ew", pady=(0, 12))
    card_values = {}
    for column, label in enumerate(("Total", *STATUSES)):
        cards.columnconfigure(column, weight=1, uniform="cards")
        background, foreground = STATUS_COLORS.get(label, ("#e5ebf5", "#243d60"))
        card = tk.Frame(cards, background=background)
        card.grid(row=0, column=column, sticky="ew", padx=(0, 6))
        card_values[label] = tk.StringVar(root, "0")
        tk.Label(card, textvariable=card_values[label], background=background,
                 foreground=foreground, font=("TkDefaultFont", 17, "bold")).pack(
                     anchor="w", padx=12, pady=(5, 0))
        tk.Label(card, text=label, background=background, foreground=foreground).pack(
            anchor="w", padx=12, pady=(0, 6))

    body = ttk.Frame(content)
    body.grid(row=1, column=0, sticky="nsew")
    body.columnconfigure(1, weight=1)
    body.rowconfigure(0, weight=1)

    form = ttk.LabelFrame(body, text="Complaint details", padding=10)
    form.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
    form.columnconfigure((0, 1), weight=1, uniform="form")
    fields = {}
    for key, label, row, column, span in (
        ("name", "Name *", 0, 0, 1),
        ("phone", "Phone *", 0, 1, 1),
        ("subject", "Subject *", 2, 0, 2),
        ("description", "Description *", 4, 0, 2),
        ("assigned_to", "Assigned to", 6, 0, 1),
        ("status", "Status", 6, 1, 1),
        ("resolution_notes", "Resolution notes", 8, 0, 2),
    ):
        padx = (0, 7) if span == 1 and column == 0 else 0
        ttk.Label(form, text=label).grid(row=row, column=column, sticky="w")
        if key in ("description", "resolution_notes"):
            field = tk.Text(form, width=30, height=2, wrap="word", undo=True,
                            font="TkDefaultFont", padx=4, pady=3)
        elif key == "status":
            field = ttk.Combobox(form, values=STATUSES, state="readonly", width=12)
            field.set("Pending")
        else:
            field = ttk.Entry(form, width=14)
        field.grid(row=row + 1, column=column, columnspan=span, sticky="ew",
                   padx=padx, pady=(1, 4))
        fields[key] = field

    buttons = ttk.Frame(form)
    buttons.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(4, 0))
    for column in range(2):
        buttons.columnconfigure(column, weight=1, uniform="buttons")

    records = ttk.LabelFrame(body, text="Complaints", padding=10)
    records.grid(row=0, column=1, sticky="nsew")
    records.columnconfigure(0, weight=1)
    records.rowconfigure(1, weight=1)
    search_bar = ttk.Frame(records)
    search_bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    ttk.Label(search_bar, text="Search").pack(side="left", padx=(0, 8))
    search = tk.StringVar(root)
    ttk.Entry(search_bar, textvariable=search).pack(side="left", fill="x", expand=True)
    ttk.Button(search_bar, text="Reset", command=lambda: search.set("")).pack(
        side="left", padx=(6, 0))

    table_frame = ttk.Frame(records)
    table_frame.grid(row=1, column=0, sticky="nsew")
    table_frame.columnconfigure(0, weight=1)
    table_frame.rowconfigure(0, weight=1)
    columns = (
        ("id", "ID", 48), ("name", "Name", 120), ("phone", "Phone", 120),
        ("subject", "Subject", 190), ("assigned_to", "Assigned to", 125),
        ("status", "Status", 105), ("created_at", "Created", 160),
        ("updated_at", "Updated", 160),
    )
    table = ttk.Treeview(table_frame, columns=[key for key, _, _ in columns],
                         show="headings", selectmode="browse")
    table.grid(row=0, column=0, sticky="nsew")
    for key, label, width in columns:
        table.heading(key, text=label)
        table.column(key, width=width, minwidth=width, stretch=key == "subject")
    for status, (background, foreground) in STATUS_COLORS.items():
        table.tag_configure(status, background=background, foreground=foreground)
    vertical = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=table.xview)
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    result_count = tk.StringVar(root)
    ttk.Label(records, textvariable=result_count).grid(
        row=2, column=0, sticky="w", pady=(6, 0))

    selected_id = None

    def fill_form(complaint=None):
        for key, field in fields.items():
            value = complaint[key] if complaint is not None else ""
            if isinstance(field, tk.Text):
                field.delete("1.0", "end")
                field.insert("1.0", value)
                field.edit_reset()
            elif key == "status":
                field.set(value or "Pending")
            else:
                field.delete(0, "end")
                field.insert(0, value)

    def clear_form():
        nonlocal selected_id
        selected_id = None
        table.selection_remove(*table.selection())
        fill_form()
        update_button.state(["disabled"])
        delete_button.state(["disabled"])
        fields["name"].focus_set()

    def refresh_table():
        # Keep an editing selection when it still matches the current search.
        complaints = find_complaints(database, search.get())
        table.delete(*table.get_children())
        for complaint in complaints:
            table.insert("", "end", iid=str(complaint["id"]),
                         values=[complaint[key] for key, _, _ in columns],
                         tags=(complaint["status"],))
        result_count.set(f"{len(complaints)} shown · Search by name, phone, subject, or status")
        if selected_id is not None:
            if table.exists(str(selected_id)):
                table.selection_set(str(selected_id))
                table.see(str(selected_id))
            else:
                clear_form()

    def refresh_dashboard():
        for label, count in get_statistics(database).items():
            card_values[label].set(str(count))

    def select_complaint(_event):
        nonlocal selected_id
        selection = table.selection()
        if not selection:
            return
        complaint_id = int(selection[0])
        if complaint_id == selected_id:
            return
        complaint = get_complaint(database, complaint_id)
        if complaint is None:
            clear_form()
            refresh_table()
            return
        selected_id = complaint_id
        fill_form(complaint)
        update_button.state(["!disabled"])
        delete_button.state(["!disabled"])

    def read_form():
        values = []
        required = {"name": "Name", "phone": "Phone", "subject": "Subject",
                    "description": "Description"}
        for key, field in fields.items():
            value = (field.get("1.0", "end-1c")
                     if isinstance(field, tk.Text) else field.get()).strip()
            if key in required and not value:
                messagebox.showwarning("Required field", f"Enter {required[key].lower()}.",
                                       parent=root)
                field.focus_set()
                return None
            values.append(value)
        return values

    def save_complaint(edit=False):
        if edit and selected_id is None:
            return
        values = read_form()
        if values is None:
            return
        try:
            if edit:
                if not update_complaint(database, selected_id, values):
                    messagebox.showwarning("Complaint missing",
                                           "This complaint no longer exists.", parent=root)
            else:
                add_complaint(database, values)
        except sqlite3.Error as error:
            messagebox.showerror("Save failed", str(error), parent=root)
            return
        clear_form()
        refresh_table()
        refresh_dashboard()

    def remove_selected():
        if selected_id is None or not messagebox.askyesno(
            "Delete complaint", f"Delete complaint #{selected_id}?", parent=root
        ):
            return
        try:
            if not delete_complaint(database, selected_id):
                messagebox.showwarning("Complaint missing",
                                       "This complaint no longer exists.", parent=root)
        except sqlite3.Error as error:
            messagebox.showerror("Delete failed", str(error), parent=root)
            return
        clear_form()
        refresh_table()
        refresh_dashboard()

    add_button = ttk.Button(buttons, text="Add", style="Accent.TButton",
                            command=save_complaint)
    update_button = ttk.Button(buttons, text="Update", command=lambda: save_complaint(True))
    delete_button = ttk.Button(buttons, text="Delete", command=remove_selected)
    clear_button = ttk.Button(buttons, text="Clear", command=clear_form)
    for index, button in enumerate((add_button, update_button, delete_button, clear_button)):
        button.grid(row=index // 2, column=index % 2, sticky="ew", padx=2, pady=2)

    clear_form()
    refresh_table()
    refresh_dashboard()
    table.bind("<<TreeviewSelect>>", select_complaint)
    search.trace_add("write", lambda *_args: refresh_table())


def main():
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError as error:
        raise SystemExit(
            "Tkinter is required. On Ubuntu 25.10, run: sudo apt install python3.13-tk"
        ) from error

    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise SystemExit(f"Could not open the Tkinter window: {error}") from error

    # Use the script's directory for storage regardless of the launch directory.
    try:
        database = sqlite3.connect(DATABASE_PATH)
        database.row_factory = sqlite3.Row
    except sqlite3.Error as error:
        messagebox.showerror("Database error", str(error), parent=root)
        root.destroy()
        return 1
    try:
        create_table(database)
        build_interface(root, database)
        root.mainloop()
    except sqlite3.Error as error:
        messagebox.showerror("Database error", str(error), parent=root)
        root.destroy()
        return 1
    finally:
        database.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
