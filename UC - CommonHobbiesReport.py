# common_hobbies_gui.py
# Tkinter app to run your "common hobbies" SQL, display results in a table,
# let you copy as TSV (paste directly into Excel), and export CSV.

import sqlite3
import csv
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

SQL = """
SELECT
  h.hobbyID,
  h.studentHobby,
  COUNT(DISTINCT uh.bannerID) AS user_count,
  group_concat(DISTINCT (u.firstName || ' ' || u.lastName)) AS users
FROM UserHobbyConnection AS uh
JOIN Hobby AS h
  ON h.hobbyID = uh.hobbyID
JOIN SAYHIUSER AS u
  ON u.bannerID = uh.bannerID
GROUP BY h.hobbyID, h.studentHobby
HAVING COUNT(DISTINCT uh.bannerID) >= 2
ORDER BY user_count DESC, h.studentHobby;
"""

DEFAULT_HEADERS = ["hobbyID", "studentHobby", "user_count", "users"]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Common Hobbies Report")
        self.geometry("980x560")

        default_db = Path(__file__).resolve().parent / "SayHiDB_CS-3710.db"
        self.db_path_var = tk.StringVar(value=str(default_db))
        self.status_var = tk.StringVar(value="Loaded default DB path. Click Run Query.")

        self.headers = list(DEFAULT_HEADERS)
        self.rows = []

        self._build_ui()

    def _build_ui(self):
        # Top controls
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="SQLite DB file:").grid(row=0, column=0, sticky="w")
        db_entry = ttk.Entry(top, textvariable=self.db_path_var, width=70)
        db_entry.grid(row=0, column=1, sticky="we", padx=(8, 8))

        ttk.Button(top, text="Browse...", command=self.browse_db).grid(row=0, column=2, sticky="e")
        ttk.Button(top, text="Run Query", command=self.run_query).grid(row=0, column=3, sticky="e", padx=(8, 0))

        top.columnconfigure(1, weight=1)

        # Buttons row
        btns = ttk.Frame(self, padding=(10, 0, 10, 10))
        btns.pack(fill="x")

        ttk.Button(btns, text="Copy (Excel/TSV)", command=self.copy_tsv).pack(side="left")
        ttk.Button(btns, text="Export CSV...", command=self.export_csv).pack(side="left", padx=(8, 0))
        ttk.Button(btns, text="Clear", command=self.clear_table).pack(side="left", padx=(8, 0))

        # Table area
        mid = ttk.Frame(self, padding=(10, 0, 10, 0))
        mid.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(mid, columns=DEFAULT_HEADERS, show="headings")
        for col in DEFAULT_HEADERS:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="w", width=150, stretch=True)

        vsb = ttk.Scrollbar(mid, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(mid, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        mid.columnconfigure(0, weight=1)
        mid.rowconfigure(0, weight=1)

        # Status bar
        status = ttk.Frame(self, padding=10)
        status.pack(fill="x")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")

        # Tip
        tip = ttk.Label(
            self,
            padding=(10, 0, 10, 10),
            text="Tip: Use Copy (Excel/TSV), then open Excel and paste (Ctrl+V)."
        )
        tip.pack(fill="x")

    def browse_db(self):
        path = filedialog.askopenfilename(
            title="Select SQLite database",
            filetypes=[
                ("SQLite DB", "*.sqlite *.db *.sqlite3"),
                ("All files", "*.*"),
            ],
        )
        if path:
            self.db_path_var.set(path)
            self.status_var.set("Ready. Click Run Query.")

    def run_query(self):
        db_path = self.db_path_var.get().strip()

        # Fix common Windows path issue: \S becomes escape; recommend raw string, but here we handle:
        db_path = os.path.expanduser(db_path)

        if not db_path:
            messagebox.showerror("Missing DB Path", "Please select a database file.")
            return

        if not Path(db_path).exists():
            messagebox.showerror("DB Not Found", f"Can't find database file:\n{db_path}")
            return

        try:
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            cur.execute(SQL)
            rows = cur.fetchall()
            headers = [d[0] for d in cur.description]
            con.close()
        except Exception as e:
            messagebox.showerror("Query Error", str(e))
            return

        self.headers = headers
        self.rows = rows

        self._load_table(headers, rows)
        self.status_var.set(f"Loaded {len(rows)} row(s). Use Copy (Excel/TSV) or Export CSV.")

    def _load_table(self, headers, rows):
        # Rebuild columns to match query output
        self.tree.delete(*self.tree.get_children())

        self.tree["columns"] = headers
        for col in headers:
            self.tree.heading(col, text=col)
            # heuristic widths
            w = 120
            if col.lower() in ("users", "studenthobby"):
                w = 280
            if col.lower() in ("user_count",):
                w = 100
            self.tree.column(col, anchor="w", width=w, stretch=True)

        for r in rows:
            self.tree.insert("", "end", values=[("" if v is None else v) for v in r])

    def copy_tsv(self):
        if not self.rows:
            messagebox.showinfo("Nothing to Copy", "Run the query first (no rows loaded).")
            return

        # TSV is best for Excel paste: columns separated by tabs, rows by newlines
        lines = []
        lines.append("\t".join(self.headers))
        for r in self.rows:
            vals = ["" if v is None else str(v) for v in r]
            # replace internal newlines so Excel paste stays aligned
            vals = [v.replace("\r", " ").replace("\n", " ") for v in vals]
            lines.append("\t".join(vals))

        tsv = "\n".join(lines)
        self.clipboard_clear()
        self.clipboard_append(tsv)
        self.update()  # keep clipboard after app closes on some platforms

        self.status_var.set("Copied to clipboard as TSV. Paste into Excel (Ctrl+V).")

    def export_csv(self):
        if not self.rows:
            messagebox.showinfo("Nothing to Export", "Run the query first (no rows loaded).")
            return

        path = filedialog.asksaveasfilename(
            title="Save CSV",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("All files", "*.*")],
            initialfile="common_hobbies_report.csv",
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(self.headers)
                w.writerows(self.rows)
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
            return

        self.status_var.set(f"Exported CSV: {path}")

    def clear_table(self):
        self.rows = []
        self.headers = list(DEFAULT_HEADERS)
        self.tree.delete(*self.tree.get_children())
        self._load_table(DEFAULT_HEADERS, [])
        self.status_var.set("Cleared. Choose a database and click Run Query.")

if __name__ == "__main__":
    app = App()
    app.mainloop()
