import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
from pathlib import Path

# -------------------------------------------------------
# Script launcher helpers
# -------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

SCRIPT_ALIASES = {
    "add_user": ["UC - AddUser.py", "UC - AddUser (1).py"],
    "delete_user": ["UC - DeleteUser.py", "UC - DeleteUser (1).py"],
    "modify_user": ["UC - ModifyUser.py", "UC - ModifyUser (1).py"],
    "generate_user_list": ["UC - GenerateUserList.py", "UC - GenerateUserList (1).py"],
    "link_common_interests": ["UC - Link Users Common Interests.py", "UC - Link Users Common Interests (1).py"],
    "link_common_hobbies": ["UC - Link Users Common Hobbies.py", "UC - Link Users Common Hobbies (1).py"],
    "common_interests_report": ["UC - CommonInterestsReport.py", "CommonInterestsReport.py"],
    "common_hobbies_report": ["UC - CommonHobbiesReport.py", "CommonHobbiesReport.py"],
}

def find_script(script_key: str):
    for candidate in SCRIPT_ALIASES.get(script_key, []):
        path = BASE_DIR / candidate
        if path.exists():
            return path
    return None

# -------------------------------------------------------
# UI helper functions
# -------------------------------------------------------
def open_dashboard():
    status_var.set("Viewing dashboard")

def launch_use_case(script_key, display_name):
    script_path = find_script(script_key)

    if script_path is None:
        expected = "\n".join(SCRIPT_ALIASES.get(script_key, []))
        messagebox.showerror(
            "File Not Found",
            f"Could not find a Python file for {display_name}.\n\nExpected one of:\n{expected}"
        )
        status_var.set(f"Launch failed for {display_name}")
        return

    try:
        subprocess.Popen([sys.executable, str(script_path)], cwd=str(BASE_DIR))
        status_var.set(f"Opened {display_name}")
    except Exception as e:
        messagebox.showerror("Launch Error", f"Could not open {display_name}.\n\n{e}")
        status_var.set(f"Launch failed for {display_name}")

def on_enter(e, color):
    e.widget["bg"] = color

def on_leave(e, color):
    e.widget["bg"] = color

def make_hover(button, normal_color, hover_color):
    button.bind("<Enter>", lambda e: on_enter(e, hover_color))
    button.bind("<Leave>", lambda e: on_leave(e, normal_color))

# -------------------------------------------------------
# Main Window
# -------------------------------------------------------
root = tk.Tk()
root.title("SayHi Social Network")
root.geometry("1320x760")
root.configure(bg="#f3f6fb")
root.resizable(False, False)
#--root.attributes('-topmost', True)

BG_MAIN = "#f3f6fb"
SIDEBAR_BG = "#0f172a"
SIDEBAR_ACCENT = "#1d4ed8"
HEADER_BG = "#ffffff"
CARD_BG = "#ffffff"
PRIMARY = "#2563eb"
PRIMARY_HOVER = "#1d4ed8"
TEXT_DARK = "#0f172a"
TEXT_MUTED = "#64748b"
BORDER = "#dbe3ef"
SUCCESS = "#16a34a"
SOFT_BLUE = "#eef4ff"

status_var = tk.StringVar(value="Welcome to SayHi")

sidebar = tk.Frame(root, bg=SIDEBAR_BG, width=265)
sidebar.pack(side="left", fill="y")

main_area = tk.Frame(root, bg=BG_MAIN)
main_area.pack(side="right", fill="both", expand=True)

header = tk.Frame(main_area, bg=HEADER_BG, height=90, highlightbackground=BORDER, highlightthickness=1)
header.pack(fill="x")
header.pack_propagate(False)

content = tk.Frame(main_area, bg=BG_MAIN)
content.pack(fill="both", expand=True, padx=24, pady=20)

status_bar = tk.Label(
    main_area,
    textvariable=status_var,
    bg="#eaf0f8",
    fg=TEXT_MUTED,
    font=("Arial", 10),
    anchor="w",
    padx=12,
    pady=8,
)
status_bar.pack(fill="x", side="bottom")

# -------------------------------------------------------
# Sidebar
# -------------------------------------------------------
logo_frame = tk.Frame(sidebar, bg=SIDEBAR_BG)
logo_frame.pack(fill="x", padx=20, pady=(25, 15))

logo_icon = tk.Label(
    logo_frame,
    text="S",
    font=("Arial", 22, "bold"),
    fg="white",
    bg=SIDEBAR_ACCENT,
    width=2,
    height=1,
)
logo_icon.pack(side="left", padx=(0, 10))

logo_text_frame = tk.Frame(logo_frame, bg=SIDEBAR_BG)
logo_text_frame.pack(side="left")

tk.Label(
    logo_text_frame,
    text="SayHi",
    font=("Arial", 18, "bold"),
    fg="white",
    bg=SIDEBAR_BG,
).pack(anchor="w")

tk.Label(
    logo_text_frame,
    text="Social Dashboard",
    font=("Arial", 10),
    fg="#94a3b8",
    bg=SIDEBAR_BG,
).pack(anchor="w")

tk.Frame(sidebar, bg="#1e293b", height=1).pack(fill="x", padx=20, pady=15)

tk.Label(
    sidebar,
    text="NAVIGATION",
    font=("Arial", 10, "bold"),
    fg="#94a3b8",
    bg=SIDEBAR_BG,
).pack(anchor="w", padx=20, pady=(5, 10))

def create_sidebar_button(text, command):
    btn = tk.Button(
        sidebar,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=SIDEBAR_BG,
        fg=PRIMARY,
        activebackground="#1e293b",
        activeforeground=PRIMARY,
        relief="flat",
        bd=0,
        anchor="w",
        padx=20,
        pady=12,
        cursor="hand2",
    )
    btn.pack(fill="x", padx=12, pady=4)
    make_hover(btn, SIDEBAR_BG, "#1e293b")
    return btn

create_sidebar_button("Dashboard", open_dashboard)
create_sidebar_button("Add User", lambda: launch_use_case("add_user", "Add User"))
create_sidebar_button("Delete User", lambda: launch_use_case("delete_user", "Delete User"))
create_sidebar_button("Modify User", lambda: launch_use_case("modify_user", "Modify User"))
create_sidebar_button("Generate User List", lambda: launch_use_case("generate_user_list", "Generate User List"))
create_sidebar_button("Link Common Interests", lambda: launch_use_case("link_common_interests", "Link Common Interests"))
create_sidebar_button("Link Common Hobbies", lambda: launch_use_case("link_common_hobbies", "Link Common Hobbies"))
create_sidebar_button("Common Interests Report", lambda: launch_use_case("common_interests_report", "Common Interests Report"))
create_sidebar_button("Common Hobbies Report", lambda: launch_use_case("common_hobbies_report", "Common Hobbies Report"))
create_sidebar_button("Exit Application", root.destroy)

tk.Label(
    sidebar,
    text="Built for user management,\nmatching, assignments, and reporting.",
    font=("Arial", 10),
    fg="#94a3b8",
    bg=SIDEBAR_BG,
    justify="left",
).pack(side="bottom", anchor="w", padx=20, pady=20)

# -------------------------------------------------------
# Header
# -------------------------------------------------------
header_left = tk.Frame(header, bg=HEADER_BG)
header_left.pack(side="left", fill="y", padx=24)

tk.Label(
    header_left,
    text="Welcome back",
    font=("Arial", 10),
    fg=TEXT_MUTED,
    bg=HEADER_BG,
).pack(anchor="w", pady=(16, 0))

tk.Label(
    header_left,
    text="SayHi Network Management",
    font=("Arial", 22, "bold"),
    fg=TEXT_DARK,
    bg=HEADER_BG,
).pack(anchor="w")

header_right = tk.Frame(header, bg=HEADER_BG)
header_right.pack(side="right", padx=24)

profile_badge = tk.Label(
    header_right,
    text="ADMIN",
    font=("Arial", 10, "bold"),
    fg=PRIMARY,
    bg="#dbeafe",
    padx=14,
    pady=8,
)
profile_badge.pack(pady=22)

# -------------------------------------------------------
# Card helpers
# -------------------------------------------------------
def create_card(parent, title, subtitle=None, width=320, height=320):
    card = tk.Frame(
        parent,
        bg=CARD_BG,
        highlightbackground=BORDER,
        highlightthickness=1,
        width=width,
        height=height,
    )
    card.pack_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 15, "bold"),
        fg=TEXT_DARK,
        bg=CARD_BG,
    ).pack(anchor="w", padx=18, pady=(18, 4))

    if subtitle:
        tk.Label(
            card,
            text=subtitle,
            font=("Arial", 10),
            fg=TEXT_MUTED,
            bg=CARD_BG,
            justify="left",
            wraplength=270,
        ).pack(anchor="w", padx=18, pady=(0, 10))

    return card

def create_action_button(parent, text, command, primary=False, width=24):
    bg = PRIMARY if primary else SOFT_BLUE
    fg = "white" if primary else PRIMARY
    hover = PRIMARY_HOVER if primary else "#dbeafe"

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=bg,
        fg=fg,
        activebackground=hover,
        activeforeground="white" if primary else fg,
        relief="flat",
        bd=0,
        padx=14,
        pady=10,
        cursor="hand2",
        width=width,
    )
    make_hover(btn, bg, hover)
    return btn

# -------------------------------------------------------
# Hero card
# -------------------------------------------------------
hero = tk.Frame(
    content,
    bg="#eaf2ff",
    height=135,
    highlightbackground=BORDER,
    highlightthickness=1,
)
hero.pack(fill="x", pady=(0, 18))
hero.pack_propagate(False)

hero_left = tk.Frame(hero, bg="#eaf2ff")
hero_left.pack(side="left", fill="both", expand=True, padx=22, pady=18)

tk.Label(
    hero_left,
    text="Professional Social Networking Control Center",
    font=("Arial", 20, "bold"),
    fg=TEXT_DARK,
    bg="#eaf2ff",
).pack(anchor="w")

tk.Label(
    hero_left,
    text="Manage users, assign interests and hobbies, and run connection reports from one dashboard.",
    font=("Arial", 11),
    fg=TEXT_MUTED,
    bg="#eaf2ff",
).pack(anchor="w", pady=(6, 0))

hero_right = tk.Frame(hero, bg="#eaf2ff")
hero_right.pack(side="right", padx=22, pady=18)

quick_btn = tk.Button(
    hero_right,
    text="Add New User",
    command=lambda: launch_use_case("add_user", "Add User"),
    font=("Arial", 11, "bold"),
    bg=SOFT_BLUE,
    fg=PRIMARY,
    activebackground="#dbeafe",
    activeforeground=PRIMARY,
    relief="flat",
    bd=0,
    padx=18,
    pady=10,
    cursor="hand2",
)
quick_btn.pack()
make_hover(quick_btn, SOFT_BLUE, "#dbeafe")

# -------------------------------------------------------
# Main cards row
# -------------------------------------------------------
row1 = tk.Frame(content, bg=BG_MAIN)
row1.pack(fill="x")

user_card = create_card(
    row1,
    "User Management",
    "Create, edit, and remove user profiles from the SayHi platform.",
    height=360
)
user_card.grid(row=0, column=0, padx=(0, 12), sticky="n")
create_action_button(user_card, "Add User", lambda: launch_use_case("add_user", "Add User")).pack(pady=(8, 10))
create_action_button(user_card, "Modify User", lambda: launch_use_case("modify_user", "Modify User")).pack(pady=10)
create_action_button(user_card, "Delete User", lambda: launch_use_case("delete_user", "Delete User")).pack(pady=10)

assignment_card = create_card(
    row1,
    "Assignments",
    "Assign students to shared interests and hobby relationships using the use case tools.",
    height=360
)
assignment_card.grid(row=0, column=1, padx=12, sticky="n")
create_action_button(assignment_card, "Link Common Interests", lambda: launch_use_case("link_common_interests", "Link Common Interests")).pack(pady=(8, 10))
create_action_button(assignment_card, "Link Common Hobbies", lambda: launch_use_case("link_common_hobbies", "Link Common Hobbies")).pack(pady=10)

reports_card = create_card(
    row1,
    "Reports",
    "Open exportable reports for user lists, common interests, and common hobbies.",
    height=360
)
reports_card.grid(row=0, column=2, padx=(12, 0), sticky="n")
create_action_button(reports_card, "Generate User List", lambda: launch_use_case("generate_user_list", "Generate User List")).pack(pady=(8, 10))
create_action_button(reports_card, "Common Interests Report", lambda: launch_use_case("common_interests_report", "Common Interests Report")).pack(pady=10)
create_action_button(reports_card, "Common Hobbies Report", lambda: launch_use_case("common_hobbies_report", "Common Hobbies Report")).pack(pady=10)

# -------------------------------------------------------
# Bottom row - only Quick Actions now
# -------------------------------------------------------
row2 = tk.Frame(content, bg=BG_MAIN)
row2.pack(fill="x", pady=(18, 0))

spacer = tk.Frame(row2, bg=BG_MAIN)
spacer.pack(side="left", fill="both", expand=True)

actions_card = tk.Frame(
    row2,
    bg=CARD_BG,
    highlightbackground=BORDER,
    highlightthickness=1,
    width=310,
    height=165,
)
actions_card.pack(side="right")
actions_card.pack_propagate(False)

tk.Label(
    actions_card,
    text="Quick Actions",
    font=("Arial", 14, "bold"),
    fg=TEXT_DARK,
    bg=CARD_BG,
).pack(anchor="w", padx=18, pady=(16, 8))

create_action_button(
    actions_card,
    text="Open User List",
    command=lambda: launch_use_case("generate_user_list", "Generate User List"),
    width=18,
).pack(anchor="w", padx=18, pady=4)

mini_exit = tk.Button(
    actions_card,
    text="Close Application",
    command=root.destroy,
    font=("Arial", 10, "bold"),
    bg="#fee2e2",
    fg="#b91c1c",
    activebackground="#fecaca",
    activeforeground="#b91c1c",
    relief="flat",
    bd=0,
    padx=12,
    pady=8,
    cursor="hand2",
    width=18,
)
mini_exit.pack(anchor="w", padx=18, pady=8)
make_hover(mini_exit, "#fee2e2", "#fecaca")

tk.Label(
    actions_card,
    text="Status: System ready",
    font=("Arial", 10),
    fg=SUCCESS,
    bg=CARD_BG,
).pack(anchor="w", padx=18, pady=(4, 0))

root.mainloop()
