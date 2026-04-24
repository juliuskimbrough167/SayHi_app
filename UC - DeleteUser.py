import tkinter as tk
from tkinter import messagebox
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "SayHiDB_CS-3710.db")

# -------------------------
# DELETE FUNCTION
# -------------------------
def delete_user():
    bannerID = banner_id_var.get().strip()

    if not bannerID:
        messagebox.showerror("Error", "Banner ID is required.")
        return

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Check if Banner ID exists
        cursor.execute("SELECT * FROM SAYHIUSER WHERE bannerID = ?", (bannerID,))
        record = cursor.fetchone()

        if not record:
            messagebox.showwarning("Not Found", "No user found with that Banner ID.")
            conn.close()
            return

        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete Banner ID: {bannerID}?"
        )

        if confirm:
            cursor.execute("DELETE FROM SAYHIUSER WHERE bannerID = ?", (bannerID,))
            conn.commit()
            messagebox.showinfo("Success", "User deleted successfully.")
            banner_id_var.set("")

        conn.close()

    except Exception as e:
        messagebox.showerror("Database Error", str(e))


# -------------------------
# GUI SETUP
# -------------------------
root = tk.Tk()
root.title("Delete User")
root.geometry("350x300")
root.resizable(False, False)
root.attributes('-topmost',True)


main_frame = tk.Frame(root, padx=30, pady=30)
main_frame.pack(fill="both", expand=True)

# Title
title_label = tk.Label(main_frame, text="Delete User", font=("Arial", 16, "bold"))
title_label.pack(anchor="w", pady=(0, 20))

# Banner ID Label

banner_label = tk.Label(main_frame, text="Banner ID", font=("Arial", 12))
banner_label.pack(anchor="w")

banner_id_var = tk.StringVar()

banner_entry = tk.Entry(main_frame, textvariable=banner_id_var, width=30, font=("Arial", 12))
banner_entry.pack(anchor="w", pady=(5, 20))

# Submit Button
submit_button = tk.Button(
    main_frame,
    text="Submit",
    width=15,
    command=delete_user
)
submit_button.pack(anchor="w")

root.mainloop()
