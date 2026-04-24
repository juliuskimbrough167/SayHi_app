import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from pathlib import Path

# Nick Tura, Konner Hauck

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "SayHiDB_CS-3710.db")

# -------------------------------------------------------
# DB helpers
# -------------------------------------------------------
def connect_db():
    return sqlite3.connect(DB_PATH)

def fetch_users():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT bannerID, emailAddress, firstName, lastName
        FROM SAYHIUSER
        ORDER BY lastName, firstName
    """)

    rows = cur.fetchall()
    conn.close()
    return rows

def fetch_all_interests():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT interestID, studentInterest
        FROM Interests
        ORDER BY studentInterest
    """)

    rows = cur.fetchall()
    conn.close()
    return rows

def fetch_user_interest_ids(banner_id):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT interestID
        FROM UserInterestConnection
        WHERE bannerID = ?
    """, (banner_id,))

    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return set(rows)

def save_user_interests(banner_id, interest_ids):
    conn = connect_db()
    cur = conn.cursor()

    # Remove old interests for this user
    cur.execute("DELETE FROM UserInterestConnection WHERE bannerID = ?", (banner_id,))

    # Add selected interests back
    cur.executemany(
        "INSERT INTO UserInterestConnection (bannerID, interestID) VALUES (?, ?)",
        [(banner_id, iid) for iid in interest_ids]
    )

    conn.commit()
    conn.close()

def fetch_report_rows(name_search=""):
    conn = connect_db()
    cur = conn.cursor()

    query = """
    SELECT
        u.bannerID,
        u.emailAddress,
        u.firstName,
        u.lastName,
        COALESCE(GROUP_CONCAT(i.studentInterest, ', '), '') AS interests
    FROM SAYHIUSER u
    LEFT JOIN UserInterestConnection uic
        ON u.bannerID = uic.bannerID
    LEFT JOIN Interests i
        ON uic.interestID = i.interestID
    WHERE 1=1
    """

    params = []

    if name_search.strip():
        query += " AND (u.firstName LIKE ? OR u.lastName LIKE ?)"
        pattern = f"%{name_search.strip()}%"
        params.extend([pattern, pattern])

    query += """
    GROUP BY u.bannerID, u.emailAddress, u.firstName, u.lastName
    ORDER BY u.lastName, u.firstName
    """

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows

# -------------------------------------------------------
# UI actions
# -------------------------------------------------------
def get_selected_banner_id():
    selected = users_tree.selection()
    if not selected:
        return None
    return users_tree.item(selected[0], "values")[0]

def load_users_list():
    users = fetch_users()
    users_tree.delete(*users_tree.get_children())

    for r in users:
        users_tree.insert("", "end", values=r)

def load_interests_list():
    global interests_cache
    interests_cache = fetch_all_interests()

    interests_listbox.delete(0, tk.END)

    for iid, label in interests_cache:
        interests_listbox.insert(tk.END, f"{label} ({iid})")

def on_user_select(event=None):
    banner_id = get_selected_banner_id()
    if not banner_id:
        return

    selected_interest_ids = fetch_user_interest_ids(banner_id)

    interests_listbox.selection_clear(0, tk.END)

    for idx, (iid, _) in enumerate(interests_cache):
        if iid in selected_interest_ids:
            interests_listbox.selection_set(idx)

def save_selected_interests():
    banner_id = get_selected_banner_id()

    if not banner_id:
        messagebox.showwarning("No User Selected", "Please select a user first.")
        return

    selected_indices = interests_listbox.curselection()
    selected_interest_ids = [interests_cache[i][0] for i in selected_indices]

    save_user_interests(banner_id, selected_interest_ids)

    messagebox.showinfo("Saved", "User interests saved.")
    load_report()

def load_report():
    report_tree.delete(*report_tree.get_children())

    rows = fetch_report_rows(report_name_entry.get())

    for r in rows:
        report_tree.insert("", "end", values=r)

    report_count_label.config(text=f"Total Records: {len(rows)}")

def export_report_csv():
    rows = fetch_report_rows(report_name_entry.get())

    if not rows:
        messagebox.showwarning("No Data", "No data to export.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not file_path:
        return

    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Banner ID", "Email Address", "First Name", "Last Name", "Interests"])
        writer.writerows(rows)

    messagebox.showinfo("Export Complete", "CSV exported successfully.")

# -------------------------------------------------------
# Build App
# -------------------------------------------------------
root = tk.Tk()
root.title("SayHi Users + Interests")
root.geometry("1200x700")

title = tk.Label(root, text="SayHi Users + Interests", font=("Arial", 20, "bold"))
title.pack(pady=10)

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=10, pady=10)

# =========================
# TAB 1 - Assign Interests
# =========================
tab_assign = ttk.Frame(tabs)
tabs.add(tab_assign, text="Assign Interests")

left = ttk.Frame(tab_assign)
left.pack(side="left", fill="both", expand=True, padx=10, pady=10)

right = ttk.Frame(tab_assign)
right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

ttk.Label(left, text="Users (select one)", font=("Arial", 12, "bold")).pack(anchor="w")

users_tree = ttk.Treeview(left, columns=("bannerID", "email", "first", "last"), show="headings")

for col, text, width in [
    ("bannerID", "Banner ID", 110),
    ("email", "Email Address", 220),
    ("first", "First Name", 140),
    ("last", "Last Name", 140)
]:
    users_tree.heading(col, text=text)
    users_tree.column(col, width=width)

users_tree.pack(fill="both", expand=True)
users_tree.bind("<<TreeviewSelect>>", on_user_select)

ttk.Label(right, text="Interests (multi-select)", font=("Arial", 12, "bold")).pack(anchor="w")

interests_listbox = tk.Listbox(right, selectmode=tk.MULTIPLE)
interests_listbox.pack(fill="both", expand=True)

btn_row = ttk.Frame(right)
btn_row.pack(fill="x", pady=10)

ttk.Button(btn_row, text="Save Interests", command=save_selected_interests).pack(side="left")
ttk.Button(
    btn_row,
    text="Refresh",
    command=lambda: (load_users_list(), load_interests_list())
).pack(side="left", padx=10)

interests_cache = []

# =========================
# TAB 2 - Report
# =========================
tab_report = ttk.Frame(tabs)
tabs.add(tab_report, text="Report")

controls = ttk.Frame(tab_report)
controls.pack(fill="x", padx=10, pady=10)

ttk.Label(controls, text="Search Name:").pack(side="left")

report_name_entry = ttk.Entry(controls, width=25)
report_name_entry.pack(side="left", padx=8)

ttk.Button(controls, text="Apply", command=load_report).pack(side="left", padx=5)
ttk.Button(
    controls,
    text="Clear",
    command=lambda: (report_name_entry.delete(0, tk.END), load_report())
).pack(side="left")
ttk.Button(controls, text="Export CSV", command=export_report_csv).pack(side="left", padx=10)

report_frame = ttk.Frame(tab_report)
report_frame.pack(fill="both", expand=True)

report_tree = ttk.Treeview(
    report_frame,
    columns=("bannerID", "email", "first", "last", "interests"),
    show="headings"
)

for col, text, width in [
    ("bannerID", "Banner ID", 110),
    ("email", "Email Address", 220),
    ("first", "First Name", 140),
    ("last", "Last Name", 140),
    ("interests", "Interests", 500)
]:
    report_tree.heading(col, text=text)
    report_tree.column(col, width=width)

report_tree.pack(fill="both", expand=True)

report_count_label = ttk.Label(tab_report, text="Total Records: 0")
report_count_label.pack(pady=5)

load_users_list()
load_interests_list()
load_report()

root.mainloop()
