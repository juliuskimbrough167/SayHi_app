import tkinter as tk
from tkinter import messagebox
import sqlite3
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "SayHiDB_CS-3710.db")

def debug_database():
    try:
        print("========== DEBUG INFO ==========")
        print("Database path:", DB_PATH)
        print("File exists:", os.path.exists(DB_PATH))
        print("Absolute path:", os.path.abspath(DB_PATH))

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables found:", tables)

        if ('Interests',) in tables:
            print("Interests table exists.")
            cursor.execute("PRAGMA table_info(Interests);")
            columns = cursor.fetchall()
            print("Interests columns:", columns)
        else:
            print("Interests table NOT found.")

        if ('Hobby',) in tables:
            print("Hobby table exists.")
            cursor.execute("PRAGMA table_info(Hobby);")
            columns = cursor.fetchall()
            print("Hobby columns:", columns)
        else:
            print("Hobby table NOT found.")

        conn.close()
        print("========== END DEBUG ==========\n")

    except Exception as e:
        print("DEBUG ERROR:", e)

def add_interest():
    interest_id = interest_id_entry.get().strip()
    student_interest = student_interest_entry.get().strip()

    if not interest_id or not student_interest:
        messagebox.showwarning("Input Error", "Please enter both InterestID and StudentInterest.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Interests (interestID, studentInterest)
            VALUES (?, ?)
        """, (interest_id, student_interest))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Interest added successfully.")
        interest_id_entry.delete(0, tk.END)
        student_interest_entry.delete(0, tk.END)

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "That InterestID already exists.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        print("Interest Insert Error:", e)

def add_hobby():
    hobby_id = hobby_id_entry.get().strip()
    student_hobby = student_hobby_entry.get().strip()

    if not hobby_id or not student_hobby:
        messagebox.showwarning("Input Error", "Please enter both HobbyID and StudentHobby.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Hobby (hobbyID, studentHobby)
            VALUES (?, ?)
        """, (hobby_id, student_hobby))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Hobby added successfully.")
        hobby_id_entry.delete(0, tk.END)
        student_hobby_entry.delete(0, tk.END)

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "That HobbyID already exists.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        print("Hobby Insert Error:", e)

# Run debug before opening GUI
debug_database()

root = tk.Tk()
root.title("Add Interest and Hobby - Debug Version")
root.geometry("500x360")
root.attributes('-topmost',True)

tk.Label(root, text="Database Path:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="e")
tk.Label(root, text=DB_PATH, wraplength=320, justify="left").grid(row=0, column=1, padx=10, pady=5, sticky="w")

# Interest Section
tk.Label(root, text="Add Interest", font=("Arial", 12, "bold")).grid(row=1, column=0, columnspan=2, pady=10)

tk.Label(root, text="InterestID").grid(row=2, column=0, padx=10, pady=5)
interest_id_entry = tk.Entry(root)
interest_id_entry.grid(row=2, column=1, padx=10, pady=5)

tk.Label(root, text="StudentInterest").grid(row=3, column=0, padx=10, pady=5)
student_interest_entry = tk.Entry(root)
student_interest_entry.grid(row=3, column=1, padx=10, pady=5)

tk.Button(root, text="Add Interest", command=add_interest).grid(row=4, column=0, columnspan=2, pady=10)

# Hobby Section
tk.Label(root, text="Add Hobby", font=("Arial", 12, "bold")).grid(row=5, column=0, columnspan=2, pady=10)

tk.Label(root, text="HobbyID").grid(row=6, column=0, padx=10, pady=5)
hobby_id_entry = tk.Entry(root)
hobby_id_entry.grid(row=6, column=1, padx=10, pady=5)

tk.Label(root, text="StudentHobby").grid(row=7, column=0, padx=10, pady=5)
student_hobby_entry = tk.Entry(root)
student_hobby_entry.grid(row=7, column=1, padx=10, pady=5)

tk.Button(root, text="Add Hobby", command=add_hobby).grid(row=8, column=0, columnspan=2, pady=10)

root.mainloop()
