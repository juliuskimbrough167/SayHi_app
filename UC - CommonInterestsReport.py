import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "SayHiDB_CS-3710.db")


def get_connection():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found: {DB_PATH}")
    return sqlite3.connect(DB_PATH)


def fetch_interest_matches():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            u1.firstName || ' ' || u1.lastName AS user1,
            u1.bannerID AS banner1,
            u2.firstName || ' ' || u2.lastName AS user2,
            u2.bannerID AS banner2,
            COUNT(DISTINCT i.interestID) AS shared_count,
            GROUP_CONCAT(DISTINCT i.studentInterest) AS shared_interests
        FROM UserInterestConnection ui1
        JOIN UserInterestConnection ui2
            ON ui1.interestID = ui2.interestID
           AND ui1.bannerID < ui2.bannerID
        JOIN SAYHIUSER u1
            ON u1.bannerID = ui1.bannerID
        JOIN SAYHIUSER u2
            ON u2.bannerID = ui2.bannerID
        JOIN Interests i
            ON i.interestID = ui1.interestID
        GROUP BY u1.bannerID, u2.bannerID, user1, user2
        HAVING COUNT(DISTINCT i.interestID) > 0
        ORDER BY shared_count DESC, user1, user2
        """
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def build_window():
    root = tk.Tk()
    root.title("SayHi Common Interests Report")
    root.geometry("980x500")

    tk.Label(root, text="Users With Common Interests", font=("Arial", 18, "bold")).pack(pady=10)

    columns = ("user1", "banner1", "user2", "banner2", "shared_count", "shared_items")
    tree = ttk.Treeview(root, columns=columns, show="headings", height=16)

    headings = {
        "user1": "User 1",
        "banner1": "Banner ID 1",
        "user2": "User 2",
        "banner2": "Banner ID 2",
        "shared_count": "# Shared Interests",
        "shared_items": "Common Interests",
    }
    widths = {
        "user1": 150,
        "banner1": 110,
        "user2": 150,
        "banner2": 110,
        "shared_count": 120,
        "shared_items": 320,
    }

    for col in columns:
        tree.heading(col, text=headings[col])
        tree.column(col, width=widths[col], anchor="center")

    scroll = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
    scroll.pack(side="right", fill="y", padx=(0, 10), pady=10)

    try:
        rows = fetch_interest_matches()
        if not rows:
            messagebox.showinfo("No Matches", "No users with common interests were found.")
        else:
            for row in rows:
                tree.insert("", "end", values=row)
    except Exception as exc:
        messagebox.showerror("Report Error", f"Could not generate interest report.\n\n{exc}")

    root.mainloop()


if __name__ == "__main__":
    build_window()
