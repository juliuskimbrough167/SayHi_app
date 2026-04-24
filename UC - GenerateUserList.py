import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv

# -----------------------------
# DATABASE PATH
# -----------------------------
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "SayHiDB_CS-3710.db")
TABLE_NAME = "SAYHIUSER"
# -----------------------------
# GET ALL MAJORS (for dropdown)
# -----------------------------
def get_majors():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT majorDesc FROM MajorReference ORDER BY majorDesc")
    majors = [row[0] for row in cursor.fetchall()]

    conn.close()
    return majors

# -----------------------------
# FETCH USERS WITH FILTERS
# -----------------------------
def fetch_users(name_search="", major_search=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        query = """
        SELECT 
            u.bannerID,
            u.emailAddress,
            u.firstName,
            u.lastName,
            m.majorDesc
        FROM SAYHIUSER u
        LEFT JOIN MajorReference m
            ON u.major = m.majorCode
        WHERE 1=1
        """

        params = []

        # Filter by name
        if name_search:
            query += """
            AND (
                u.firstName LIKE ? OR
                u.lastName LIKE ?
            )
            """
            pattern = f"%{name_search}%"
            params.extend([pattern, pattern])

        # Filter by major
        if major_search and major_search != "All Majors":
            query += " AND m.majorDesc = ?"
            params.append(major_search)

        query += " ORDER BY u.lastName, u.firstName"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return rows

    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        return []

# -----------------------------
# LOAD DATA INTO TABLE
# -----------------------------
def load_data():
    for row in tree.get_children():
        tree.delete(row)

    name_value = name_entry.get()
    major_value = major_combo.get()

    users = fetch_users(name_value, major_value)

    for user in users:
        tree.insert("", "end", values=user)

    count_label.config(text=f"Total Records: {len(users)}")

# -----------------------------
# EXPORT TO CSV
# -----------------------------
def export_to_csv():
    name_value = name_entry.get()
    major_value = major_combo.get()

    rows = fetch_users(name_value, major_value)

    if not rows:
        messagebox.showwarning("No Data", "No data to export.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if file_path:
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Banner ID", "Email Address", "First Name", "Last Name", "Major"])
            writer.writerows(rows)

        messagebox.showinfo("Success", "Report exported successfully!")

# -----------------------------
# TKINTER GUI
# -----------------------------
root = tk.Tk()
root.title("SayHi Users Report")
root.geometry("1050x650")

title_label = tk.Label(root, text="SayHi User Report",
                       font=("Arial", 20, "bold"))
title_label.pack(pady=10)

# Filter Frame
filter_frame = tk.Frame(root)
filter_frame.pack(pady=5)

# Name Search
tk.Label(filter_frame, text="Search Name:",
         font=("Arial", 12)).grid(row=0, column=0, padx=5)

name_entry = tk.Entry(filter_frame, font=("Arial", 12), width=25)
name_entry.grid(row=0, column=1, padx=5)

# Major Dropdown
tk.Label(filter_frame, text="Filter by Major:",
         font=("Arial", 12)).grid(row=0, column=2, padx=5)

majors_list = ["All Majors"] + get_majors()

major_combo = ttk.Combobox(filter_frame,
                           values=majors_list,
                           font=("Arial", 11),
                           state="readonly",
                           width=25)

major_combo.current(0)
major_combo.grid(row=0, column=3, padx=5)

# Buttons
search_button = tk.Button(filter_frame,
                          text="Apply Filters",
                          font=("Arial", 11),
                          command=load_data)
search_button.grid(row=0, column=4, padx=5)

clear_button = tk.Button(filter_frame,
                         text="Clear",
                         font=("Arial", 11),
                         command=lambda: (
                             name_entry.delete(0, tk.END),
                             major_combo.current(0),
                             load_data()
                         ))
clear_button.grid(row=0, column=5, padx=5)

export_button = tk.Button(filter_frame,
                          text="Export to CSV",
                          font=("Arial", 11),
                          command=export_to_csv)
export_button.grid(row=0, column=6, padx=10)

# Table Frame
frame = tk.Frame(root)
frame.pack(fill="both", expand=True, pady=10)

scroll_y = tk.Scrollbar(frame)
scroll_y.pack(side="right", fill="y")

scroll_x = tk.Scrollbar(frame, orient="horizontal")
scroll_x.pack(side="bottom", fill="x")

columns = ("Banner ID", "Email Address", "First Name", "Last Name", "Major")

tree = ttk.Treeview(frame,
                    columns=columns,
                    show="headings",
                    yscrollcommand=scroll_y.set,
                    xscrollcommand=scroll_x.set)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=190)

tree.pack(fill="both", expand=True)

scroll_y.config(command=tree.yview)
scroll_x.config(command=tree.xview)

# Record Count Label
count_label = tk.Label(root, text="Total Records: 0",
                       font=("Arial", 12))
count_label.pack(pady=5)

# Initial Load
load_data()

root.mainloop()
