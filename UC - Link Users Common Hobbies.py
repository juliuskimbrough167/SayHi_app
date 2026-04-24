import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "SayHiDB_CS-3710.db")


class AddUserHobbyGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Add User Hobby Connection")
        self.root.geometry("430x260")
        self.root.resizable(False, False)

        self.hobby_map = {}

        self.build_gui()
        self.load_hobbies()

    def get_connection(self):
        return sqlite3.connect(DB_PATH)

    def build_gui(self):
        title_label = tk.Label(
            self.root,
            text="Add User Hobby Connection",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=15)

        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=10)

        banner_label = tk.Label(form_frame, text="Banner ID:", font=("Arial", 11))
        banner_label.grid(row=0, column=0, padx=10, pady=10, sticky="e")

        self.banner_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.banner_entry.grid(row=0, column=1, padx=10, pady=10)

        hobby_label = tk.Label(form_frame, text="Select Hobby:", font=("Arial", 11))
        hobby_label.grid(row=1, column=0, padx=10, pady=10, sticky="e")

        self.hobby_combo = ttk.Combobox(
            form_frame,
            width=25,
            state="readonly",
            font=("Arial", 11)
        )
        self.hobby_combo.grid(row=1, column=1, padx=10, pady=10)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)

        add_button = tk.Button(
            button_frame,
            text="Add Connection",
            width=15,
            font=("Arial", 11),
            command=self.add_connection
        )
        add_button.grid(row=0, column=0, padx=10)

        refresh_button = tk.Button(
            button_frame,
            text="Refresh Hobbies",
            width=15,
            font=("Arial", 11),
            command=self.load_hobbies
        )
        refresh_button.grid(row=0, column=1, padx=10)

    def load_hobbies(self):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT hobbyID, studentHobby FROM Hobby ORDER BY studentHobby")
            rows = cursor.fetchall()

            conn.close()

            self.hobby_map.clear()
            hobby_display_list = []

            for hobby_id, student_hobby in rows:
                display_text = f"{student_hobby} ({hobby_id})"
                self.hobby_map[display_text] = hobby_id
                hobby_display_list.append(display_text)

            self.hobby_combo["values"] = hobby_display_list

            if hobby_display_list:
                self.hobby_combo.current(0)
            else:
                self.hobby_combo.set("")

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Could not load hobbies:\n{e}")

    def add_connection(self):
        banner_id = self.banner_entry.get().strip()
        selected_hobby = self.hobby_combo.get().strip()

        if banner_id == "":
            messagebox.showerror("Input Error", "Please enter a Banner ID.")
            return

        if selected_hobby == "":
            messagebox.showerror("Input Error", "Please select a hobby.")
            return

        hobby_id = self.hobby_map.get(selected_hobby)

        if hobby_id is None:
            messagebox.showerror("Selection Error", "Invalid hobby selected.")
            return

        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO UserHobbyConnection (bannerID, hobbyID)
                VALUES (?, ?)
            """, (banner_id, hobby_id))

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Success",
                f"Added connection:\nBanner ID = {banner_id}\nHobby ID = {hobby_id}"
            )

            self.banner_entry.delete(0, tk.END)
            if self.hobby_combo["values"]:
                self.hobby_combo.current(0)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Could not add connection:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AddUserHobbyGUI(root)
    root.mainloop()
