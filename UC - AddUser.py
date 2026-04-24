import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "SayHiDB_CS-3710.db")

# -------------------------
# DATABASE SETUP
# -------------------------

def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS SAYHIUSER (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emailAddress TEXT NOT NULL,
            firstName TEXT NOT NULL,
            lastName TEXT NOT NULL,
            major TEXT NOT NULL,
            bannerID TEXT NOT NULL,
            housingSituation TEXT NOT NULL,
            classRank TEXT NOT NULL,
            gender TEXT NOT NULL,
            age INTEGER,
            cellNumber TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()













# -------------------------
# SUBMIT FUNCTION
# -------------------------
def submit_form():
    emailAddress = email_var.get().strip()
    firstName = first_name_var.get().strip()
    lastName = last_name_var.get().strip()
    major = major_var.get().strip()
    bannerID = banner_id_var.get().strip()
    housingSituation = housingSituation_var.get().strip()
    classRank = classRank_var.get().strip()
    gender = gender_var.get().strip()
    age = int(age_var.get().strip())
    cellNumber = cellNumber_var.get().strip()

    # Basic validation
    if not all([emailAddress, firstName, lastName, major, bannerID, housingSituation, classRank, gender, age, cellNumber]):
        messagebox.showerror("Error", "All fields are required.")
        return

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO SAYHIUSER (emailAddress, firstName, lastName, major, bannerID, housingSituation, classRank, gender, age, cellNumber)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (emailAddress, firstName, lastName, major, bannerID, housingSituation, classRank, gender, age, cellNumber))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "SayHi User record saved successfully!")

        clear_form()

    except Exception as e:
        messagebox.showerror("Database Error", str(e))


# -------------------------
# CLEAR FORM
# -------------------------
def clear_form():
    email_var.set("")
    first_name_var.set("")
    last_name_var.set("")
    major_var.set("")
    banner_id_var.set("")
    housingSituation_var.set("On Campus")
    classRank_var.set("FR")
    gender_var.set("Male")
    age_var.set("")
    cellNumber_var.set("")



# -------------------------
# NEXT BUTTON
# -------------------------
def next_page():
    messagebox.showinfo("Next", "Next page clicked (not implemented).")


# -------------------------
# GUI SETUP
# -------------------------
initialize_database()

root = tk.Tk()
root.title("SayHi User Information Form")
root.geometry("600x800")
root.resizable(False, False)
root.attributes('-topmost',True)


main_frame = tk.Frame(root, padx=25, pady=25)
main_frame.pack(fill="both", expand=True)

email_var = tk.StringVar()
first_name_var = tk.StringVar()
last_name_var = tk.StringVar()
major_var = tk.StringVar()
banner_id_var = tk.StringVar()
housingSituation_var = tk.StringVar()
classRank_var = tk.StringVar()
gender_var = tk.StringVar()
age_var = tk.StringVar()
cellNumber_var = tk.StringVar()


def create_labeled_entry(parent, label_text, text_var):
    label = tk.Label(parent, text=label_text, font=("Arial", 11))
    label.pack(anchor="w", pady=(12, 3))

    entry = tk.Entry(parent, textvariable=text_var, width=30, font=("Arial", 11))
    entry.pack(anchor="w")

create_labeled_entry(main_frame, "Email", email_var)
create_labeled_entry(main_frame, "First Name", first_name_var)
create_labeled_entry(main_frame, "Last Name", last_name_var)
create_labeled_entry(main_frame, "Major", major_var)
create_labeled_entry(main_frame, "Banner ID", banner_id_var)
create_labeled_entry(main_frame, "Age", age_var)
create_labeled_entry(main_frame, "Cell Phone Number", cellNumber_var)

# housingSituation Dropdown
label = tk.Label(main_frame, text="Housing Situation", font=("Arial", 11))
label.pack(anchor="w", pady=(12, 3))

housingSituation_dropdown = ttk.Combobox(
    main_frame,
    textvariable=housingSituation_var,
    values=["On Campus", "Off Campus"],
    state="readonly",
    width=28
)
housingSituation_dropdown.pack(anchor="w", pady = (0,8))
housingSituation_dropdown.current(0)  



# classRank Dropdown
label = tk.Label(main_frame, text="Class Rank", font=("Arial", 11))
label.pack(anchor="w", pady=(12, 3))

classRank_dropdown = ttk.Combobox(
    main_frame,
    textvariable=classRank_var,
    values=["FR", "SO", "JR", "SR"],
    state="readonly",
    width=28
)
classRank_dropdown.pack(anchor="w", pady = (0,8))
classRank_dropdown.current(0)


# gender Dropdown
label = tk.Label(main_frame, text="Gender", font=("Arial", 11))
label.pack(anchor="w", pady=(12, 3))

gender_dropdown = ttk.Combobox(
    main_frame,
    textvariable=gender_var,
    values=["Male", "Female", "Non-Binary", "Prefer Not to Say"],
    state="readonly",
    width=28
)
gender_dropdown.pack(anchor="w", pady = (0,8))
gender_dropdown.current(0)





submit_button = tk.Button(
    main_frame,
    text="Submit ✓",
    width=15,
    command=submit_form
)
submit_button.pack(anchor="w")

bottom_frame = tk.Frame(root, pady=15)
bottom_frame.pack(side="bottom", fill="x")

next_button = tk.Button(
    bottom_frame,
    text="Next →",
    command=next_page
)
next_button.pack(side="right", padx=20)

page_label = tk.Label(bottom_frame, text="01")
page_label.pack(side="right")

root.mainloop()
