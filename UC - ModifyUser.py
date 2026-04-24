"""
Authors: Lisa Guizlo, Joey N
Date: March 13 2026
Purpose: To modify the data for the SAYHIUSER table.
"""
#modify_user2.py
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "SayHiDB_CS-3710.db")
TABLE_NAME = "SAYHIUSER"

FIELDS = [
    "emailAddress",
    "major",
    "housingSituation",
    "classRank",
    "gender",
    "cellNumber",
    "age"
]


class UpdateUserForm(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Update User")
        self.geometry("700x700")

        self.conn = sqlite3.connect(DB_PATH)

        # ===== Scrollable container =====
        outer = ttk.Frame(self)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)

        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        # ===== Banner ID =====
        ttk.Label(self.scrollable_frame, text="BannerID *").grid(row=0, column=0, sticky="w")
        self.banner_id = ttk.Entry(self.scrollable_frame)
        self.banner_id.grid(row=1, column=0, sticky="ew", pady=5)

        ttk.Button(self.scrollable_frame, text="Load User", command=self.load_user)\
            .grid(row=1, column=1, padx=5)

        # ===== Name row (single wrapping line) =====
        name_frame = ttk.Frame(self.scrollable_frame)
        name_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)

        name_frame.columnconfigure((0, 1, 1), weight=1)

        ttk.Label(name_frame, text="First Name").grid(row=0, column=0, sticky="w")
        ttk.Label(name_frame, text="Last Name").grid(row=0, column=1, sticky="w")

        self.first_name = ttk.Entry(name_frame)
        self.last_name = ttk.Entry(name_frame)

        self.first_name.grid(row=1, column=0, sticky="ew", padx=2)
        self.last_name.grid(row=1, column=1, sticky="ew", padx=2)

        # Store references for DB work
        self.entries = {
            "firstName": self.first_name,
            "lastName": self.last_name
        }

        # ===== Other fields =====
        current_row = 3
        for field in FIELDS:
            ttk.Label(self.scrollable_frame, text=field).grid(row=current_row, column=0, sticky="w")
            entry = ttk.Entry(self.scrollable_frame)
            entry.grid(row=current_row + 1, column=0, columnspan=2, sticky="ew", pady=3)
            self.entries[field] = entry
            current_row += 2

        # ===== Resizable studentBio =====
        ttk.Label(self.scrollable_frame, text="studentBio").grid(row=current_row, column=0, sticky="w")

        self.student_bio = tk.Text(self.scrollable_frame, height=6, wrap="word")
        self.student_bio.grid(row=current_row + 1, column=0, columnspan=2, sticky="nsew")

        bio_scroll = ttk.Scrollbar(self.scrollable_frame, orient="vertical", command=self.student_bio.yview)
        bio_scroll.grid(row=current_row + 1, column=2, sticky="ns")

        self.student_bio.configure(yscrollcommand=bio_scroll.set)

        self.entries["studentBio"] = self.student_bio

        current_row += 2

        # Make bio expandable
        self.scrollable_frame.rowconfigure(current_row, weight=1)
        self.scrollable_frame.columnconfigure(0, weight=1)

        # ===== Update button =====
        ttk.Button(self.scrollable_frame, text="Update User", command=self.update_user)\
            .grid(row=current_row + 1, column=0, pady=20)

    def load_user(self):
        banner_id = self.banner_id.get().strip()

        if not banner_id:
            messagebox.showerror("Error", "Enter a BannerID")
            return

        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM {TABLE_NAME} WHERE bannerID = ?", (banner_id,))
        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Not found", "User not found")
            return

        columns = [col[0] for col in cursor.description]
        data = dict(zip(columns, row))

        for field, widget in self.entries.items():
            value = data.get(field, "")

            if field == "studentBio":
                widget.delete("1.0", tk.END)
                widget.insert(tk.END, value or "")
            else:
                widget.delete(0, tk.END)
                widget.insert(0, value or "")

        messagebox.showinfo("Loaded", "User data loaded")

    def update_user(self):
        banner_id = self.banner_id.get().strip()

        if not banner_id:
            messagebox.showerror("Error", "BannerID required")
            return

        updates = []
        values = []

        for field, widget in self.entries.items():
            if field == "studentBio":
                value = widget.get("1.0", tk.END).strip()
            else:
                value = widget.get().strip()

            updates.append(f"{field} = ?")
            values.append(value)

        values.append(banner_id)

        query = f"""
        UPDATE {TABLE_NAME}
        SET {', '.join(updates)}
        WHERE bannerID = ?
        """

        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()

        messagebox.showinfo("Success", "User updated successfully")


if __name__ == "__main__":
    app = UpdateUserForm()
    app.mainloop()
