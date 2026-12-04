import tkinter as tk
from tkinter import messagebox
import os, subprocess, sys

from dashboard import create_sidebar, dashboard_form
from utils.db_connect import connect_database

# ---------------- IMPORT OTHER FORMS ----------------
from employee import employee_form
from supplier import supplier_form
from category import category_form
from products import product_form
from sales import sales_form


# ---------------- GLOBAL CURRENT FRAME ----------------
current_frame = None

def show_form(form_function):
    global current_frame
    if current_frame:
        current_frame.place_forget()
    current_frame = form_function(window)

def logout():
    subprocess.Popen([sys.executable, "login.py"])
    window.destroy()

# ---------------- MAIN WINDOW ----------------
window = tk.Tk()
window.title("Inventory Management System")
window.state('zoomed')
window.resizable(0, 0)
window.config(bg="white")

# Title bar
title_bg = "inventory.png"
title_img = tk.PhotoImage(file=title_bg) if os.path.exists(title_bg) else None

tk.Label(window, image=title_img, compound="left",
         text=" Inventory Management System ",
         font=("Times New Roman", 30, "bold"),
         bg="#010c48", fg="white").place(x=0, y=0, relwidth=1)

subtitle_label = tk.Label(window, text="", font=("Times New Roman", 11, "bold"),
                          bg="#4d636d", fg="white")
subtitle_label.place(x=0, y=70, relwidth=1)

logout_button = tk.Button(window, text="Logout", cursor="hand2",
                          font=("Times New Roman", 16, "bold"),
                          bg="red", fg="white", command=logout)
logout_button.place(x=1150, y=14)

# Sidebar
create_sidebar(window, show_form)

# Show Dashboard by default
show_form(dashboard_form)

# Start main loop
window.mainloop()
