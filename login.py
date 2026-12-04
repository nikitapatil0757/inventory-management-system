import tkinter as tk
from tkinter import messagebox
import mysql.connector
import os

# ---------------- OPEN MAIN GUI ----------------
def open_main():
    import main  # main.py must be in the same folder
    main.main_gui()  # call the GUI function


# ---------------- LOGIN FUNCTION ----------------
def login():
    username = user_entry.get()
    password = pass_entry.get()

    try:
        con = mysql.connector.connect(
            host="localhost", user="root", password="Nikita__30", database="inventory_db"
        )
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        result = cur.fetchone()
        con.close()

        if result:
            messagebox.showinfo("Success", "Login Successful ✅")
            login_win.destroy()
            open_main()
        else:
            messagebox.showerror("Error", "Invalid username or password ❌")
    except Exception as e:
        messagebox.showerror("Database Error", f"Error: {e}")


# ---------------- GUI ----------------
login_win = tk.Tk()
login_win.title("Login - Inventory System")
login_win.attributes("-fullscreen", True)
login_win.bind("<Escape>", lambda e: login_win.attributes("-fullscreen", False))

# Background Image
from PIL import Image, ImageTk
screen_width = login_win.winfo_screenwidth()
screen_height = login_win.winfo_screenheight()
bg_img = Image.open("background.jpeg")  # replace with your background image
bg_img = bg_img.resize((screen_width, screen_height))
bg_photo = ImageTk.PhotoImage(bg_img)
bg_label = tk.Label(login_win, image=bg_photo)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# Login Card
frame = tk.Frame(login_win, bg="white", bd=0, relief="flat")
frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=450)
frame.config(highlightbackground="#dcdde1", highlightthickness=2)

tk.Label(frame, text="🔐 Inventory Login", font=("Arial", 18, "bold"), bg="white", fg="#2d3436").pack(pady=10)

tk.Label(frame, text="👤 Username", bg="white", fg="#2d3436", font=("Arial", 11, "bold")).pack(pady=(10, 2))
user_entry = tk.Entry(frame, font=("Arial", 11), bd=2, relief="solid", width=28)
user_entry.pack(pady=5)

tk.Label(frame, text="🔑 Password", bg="white", fg="#2d3436", font=("Arial", 11, "bold")).pack(pady=(10, 2))
pass_entry = tk.Entry(frame, font=("Arial", 11), show="*", bd=2, relief="solid", width=28)
pass_entry.pack(pady=5)

def toggle_password():
    if pass_entry.cget("show") == "*":
        pass_entry.config(show="")
        toggle_btn.config(text="🙈 Hide")
    else:
        pass_entry.config(show="*")
        toggle_btn.config(text="👁 Show")

toggle_btn = tk.Button(frame, text="👁 Show", command=toggle_password, bg="white", fg="blue", bd=0, cursor="hand2")
toggle_btn.pack()

# Login Button
def on_enter(e): login_btn.config(bg="#00cec9")
def on_leave(e): login_btn.config(bg="#00b894")

login_btn = tk.Button(frame, text="LOGIN", command=login, bg="#00b894", fg="white",
                      font=("Arial", 12, "bold"), width=20, height=2, relief="flat", cursor="hand2")
login_btn.pack(pady=20)
login_btn.bind("<Enter>", on_enter)
login_btn.bind("<Leave>", on_leave)

login_win.mainloop()
